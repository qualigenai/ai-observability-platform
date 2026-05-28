# tests/inspect_db.py
import duckdb
from app.core.config import settings


def inspect_storage_engine():
    print(f"🔍 Accessing analytical ledger file: {settings.DB_FILE}\n")

    # Establish direct read-only connection to allow inspections while server is hot
    conn = duckdb.connect(settings.DB_FILE, read_only=True)
    try:
        # Query 1: Total volume record validation count
        total_traces = conn.execute("SELECT COUNT(*) FROM traces;").fetchone()[0]
        print(f"📊 Total Traces Saved: {total_traces}")

        # Query 2: Breakdown by LLM Provider model selection
        print("\n🤖 Workload Metrics Split By Model Types:")
        model_split = conn.execute("""
            SELECT model_name, COUNT(*), ROUND(AVG(latency_ms), 2) as avg_latency
            FROM traces 
            GROUP BY model_name;
        """).fetchall()
        for row in model_split:
            print(f"  • {row[0]}: {row[1]} traces ingested (Avg Latency: {row[2]}ms)")

        # Query 3: Project 2 Guardrails triggers detection count
        blocked_count = conn.execute("SELECT COUNT(*) FROM traces WHERE policy_violated = true;").fetchone()[0]
        print(f"\n🛡️ Project 2 (Guardrails) Breaches Flagged: {blocked_count}")

        # Query 4: Project 1 Hallucination evaluation metrics detection count
        degraded_count = conn.execute("SELECT COUNT(*) FROM traces WHERE hallucination_score > 0.5;").fetchone()[0]
        print(f"📉 Project 1 (Reliability) High Hallucination Events: {degraded_count}")

    except Exception as e:
        print(f"❌ Verification process extraction crash: {str(e)}")
    finally:
        conn.close()


if __name__ == "__main__":
    inspect_storage_engine()