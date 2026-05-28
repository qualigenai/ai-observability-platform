# app/api/v1/analytics.py
from fastapi import APIRouter, HTTPException, status
from app.core.database import get_db_connection
from app.core.config import settings
from app.services.drift_detector import DriftDetectorService

# CRITICAL: This establishes the router variable instance that FastAPI looks for!
router = APIRouter(prefix="/analytics", tags=["System Analytics"])


# ============================================================================
# WEEK 8 FEATURE: FINANCIAL COSTS SUMMARY ENDPOINT
# ============================================================================
@router.get("/costs/summary")
async def get_cost_summary():
    """
    Executes deep analytical aggregations across DuckDB records to extract
    financial metrics, tracking cost distributions across all model entities.
    """
    try:
        pm = settings.PRICING_MATRIX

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

        with get_db_connection() as conn:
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


# ============================================================================
# WEEK 9 FEATURE: SYSTEM PERFORMANCE DRIFT ENDPOINT
# ============================================================================
@router.get("/drift")
async def get_system_drift_analysis(window_size: int = 5, baseline_size: int = 20):
    """
    Queries historical trace timelines using windowing states to execute
    Z-Score statistical degradation monitoring across core AI reliability indexes.
    """
    try:
        with get_db_connection() as conn:
            raw_data = conn.execute("""
                SELECT latency_ms, hallucination_score, groundedness_score 
                FROM traces 
                ORDER BY timestamp ASC;
            """).fetchall()

        if len(raw_data) < (window_size + 2):
            return {
                "status": "insufficient_data",
                "message": f"Requires a minimum of {window_size + 2} recorded traces to execute statistical matrix.",
                "total_records_found": len(raw_data)
            }

        latencies = [row[0] for row in raw_data if row[0] is not None]
        hallucinations = [row[1] for row in raw_data if row[1] is not None]
        groundedness = [row[2] for row in raw_data if row[2] is not None]

        baseline_slice_lat = latencies[-baseline_size - window_size: -window_size]
        window_slice_lat = latencies[-window_size:]

        baseline_slice_hal = hallucinations[-baseline_size - window_size: -window_size]
        window_slice_hal = hallucinations[-window_size:]

        baseline_slice_grd = groundedness[-baseline_size - window_size: -window_size]
        window_slice_grd = groundedness[-window_size:]

        latency_drift = DriftDetectorService.analyze_metric_degradation(window_slice_lat, baseline_slice_lat)
        hallucination_drift = DriftDetectorService.analyze_metric_degradation(window_slice_hal, baseline_slice_hal)
        groundedness_drift = DriftDetectorService.analyze_metric_degradation(window_slice_grd, baseline_slice_grd)

        return {
            "metrics_analyzed": len(raw_data),
            "window_size_configured": window_size,
            "baseline_size_configured": baseline_size,
            "drift_report": {
                "system_latency": latency_drift,
                "ai_hallucination_index": hallucination_drift,
                "ai_groundedness_index": groundedness_drift
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate statistical drift matrix endpoints: {str(e)}"
        )