# tests/generate_report.py
from datetime import datetime
from app.core.database import get_db_connection
from app.core.config import settings


def compile_financial_cli_report():
    print("📋 Generating Executive Financial Consumption Report...")
    print(f"🕒 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 65)

    pm = settings.PRICING_MATRIX

    # Re-use our dynamic pricing calculation logic to fetch metrics directly from the DB
    sql_case_input = "CASE "
    sql_case_output = "CASE "
    for model_name, rates in pm.items():
        if model_name != "default":
            sql_case_input += f"WHEN model_name = '{model_name}' THEN (prompt_tokens / 1000000.0) * {rates['input_cost_per_million']} "
            sql_case_output += f"WHEN model_name = '{model_name}' THEN (completion_tokens / 1000000.0) * {rates['output_cost_per_million']} "

    default_in = pm.get("default", {}).get("input_cost_per_million", 2.00)
    default_out = pm.get("default", {}).get("output_cost_per_million", 10.00)
    sql_case_input += f"ELSE (prompt_tokens / 1000000.0) * {default_in} END"
    sql_case_output += f"ELSE (completion_tokens / 1000000.0) * {default_out} END"

    try:
        with get_db_connection() as conn:
            # Fetch summary
            summary = conn.execute(f"""
                SELECT 
                    COUNT(*), 
                    SUM(prompt_tokens + completion_tokens), 
                    SUM({sql_case_input} + {sql_case_output}) 
                FROM traces;
            """).fetchone()

            # Fetch model split breakdown data arrays
            breakdown = conn.execute(f"""
                SELECT 
                    model_name, 
                    COUNT(*), 
                    SUM(prompt_tokens + completion_tokens), 
                    SUM({sql_case_input} + {sql_case_output})
                FROM traces 
                GROUP BY model_name;
            """).fetchall()

        total_calls = summary[0] or 0
        total_tokens = summary[1] or 0
        total_spend = summary[2] or 0.0

        print(f"💰 Global System Spend  : ${total_spend:.6f} USD")
        print(f"📊 Total Transactions   : {total_calls} API Requests")
        print(f"🔤 Consolidated Tokens  : {total_tokens} Tokens")
        print("-" * 65)
        print(f"{'LLM PROVIDER / MODEL':<25} | {'CALLS':<8} | {'TOKENS':<12} | {'SPEND (USD)':<12}")
        print("-" * 65)

        for row in breakdown:
            m_name = row[0]
            m_calls = row[1]
            m_tokens = row[2] or 0
            m_cost = row[3] or 0.0
            print(f"{m_name:<25} | {m_calls:<8} | {m_tokens:<12} | ${m_cost:.6f}")

        print("=" * 65)
        print("✅ Report generation complete.")

    except Exception as e:
        print(f"❌ Failed to parse report tracking data arrays: {str(e)}")


if __name__ == "__main__":
    compile_financial_cli_report()