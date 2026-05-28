# app/api/v1/analytics.py
from fastapi import APIRouter, HTTPException, status
from app.core.database import get_db_connection
from app.core.config import settings

router = APIRouter(prefix="/analytics", tags=["System Analytics"])


@router.get("/costs/summary")
async def get_cost_summary():
    """
    Executes deep analytical aggregations across DuckDB records to extract
    financial metrics, tracking cost distributions across all model entities.
    """
    try:
        # Fetch pricing configurations to pass directly into our SQL engine
        pm = settings.PRICING_MATRIX

        # Build dynamic SQL conditional branches based on config weights
        # This allows financial updates in pricing.json to reflect instantly without updating database rows
        sql_case_input = "CASE "
        sql_case_output = "CASE "
        for model_name, rates in pm.items():
            if model_name != "default":
                sql_case_input += f"WHEN model_name = '{model_name}' THEN (prompt_tokens / 1000000.0) * {rates['input_cost_per_million']} "
                sql_case_output += f"WHEN model_name = '{model_name}' THEN (completion_tokens / 1000000.0) * {rates['output_cost_per_million']} "

        # Handle structural fallbacks
        default_in = pm.get("default", {}).get("input_cost_per_million", 2.00)
        default_out = pm.get("default", {}).get("output_cost_per_million", 10.00)
        sql_case_input += f"ELSE (prompt_tokens / 1000000.0) * {default_in} END"
        sql_case_output += f"ELSE (completion_tokens / 1000000.0) * {default_out} END"

        with get_db_connection() as conn:
            # 1. Calculate overall global statistics
            summary_query = f"""
                SELECT 
                    COUNT(*) as total_calls,
                    SUM(prompt_tokens) as total_prompt_tokens,
                    SUM(completion_tokens) as total_completion_tokens,
                    SUM({sql_case_input}) as total_input_cost,
                    SUM({sql_case_output}) as total_output_cost,
                    AVG(latency_ms) as avg_latency
                FROM traces;
            """
            summary_res = conn.execute(summary_query).fetchone()

            # 2. Extract metrics split by model types
            breakdown_query = f"""
                SELECT 
                    model_name,
                    COUNT(*) as calls,
                    SUM(prompt_tokens + completion_tokens) as combined_tokens,
                    SUM({sql_case_input} + {sql_case_output}) as model_total_cost
                FROM traces
                GROUP BY model_name;
            """
            breakdown_res = conn.execute(breakdown_query).fetchall()

        # Cleanly map our database array response back into JSON
        model_breakdown = {}
        for row in breakdown_res:
            model_breakdown[row[0]] = {
                "calls_processed": row[1],
                "total_tokens": row[2],
                "financial_spend": round(row[3] if row[3] is not None else 0.0, 6)
            }

        total_input_cost = summary_res[3] if summary_res[3] is not None else 0.0
        total_output_cost = summary_res[4] if summary_res[4] is not None else 0.0

        return {
            "global_metrics": {
                "total_requests_tracked": summary_res[0],
                "total_tokens_consumed": (summary_res[1] or 0) + (summary_res[2] or 0),
                "aggregated_spend_usd": round(total_input_cost + total_output_cost, 6),
                "average_latency_ms": round(summary_res[5] or 0.0, 2)
            },
            "model_distribution": model_breakdown
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate financial analytics metrics: {str(e)}"
        )