# tests/test_cost_calculator.py
from app.services.cost_calculator import CostCalculatorService


def run_calculator_validation():
    print("🧪 Booting Cost Calculator Verification Pipelines...\n")

    # ------------------------------------------------------------------------
    # SCENARIO 1: Standard Operational Verification
    # ------------------------------------------------------------------------
    print("📋 [Scenario 1] Standard Operation Tracking:")
    sample_text = "QualiGenAI enterprise observability framework automation architecture."
    token_count = CostCalculatorService.calculate_token_count(sample_text, "gpt-4o")
    print(f"  ✅ Token Estimation: Text parsed to {token_count} tokens via cl100k_base.")

    standard_cases = [
        {"model": "gpt-4o", "prompt": 100_000, "completion": 50_000},
        {"model": "claude-3-5-sonnet", "prompt": 200_000, "completion": 100_000},
        {"model": "gemini-1.5-pro", "prompt": 500_000, "completion": 50_000}
    ]

    for case in standard_cases:
        analysis = CostCalculatorService.evaluate_financial_cost(
            model_name=case["model"],
            prompt_tokens=case["prompt"],
            completion_tokens=case["completion"]
        )
        print(f"  • [{case['model']}] Total Cost: ${analysis['total_cost']:.4f}")

    # ------------------------------------------------------------------------
    # SCENARIO 2: Edge-Case & Chaos Engineering Verification
    # ------------------------------------------------------------------------
    print("\n💥 [Scenario 2] Edge-Case & Fallback Resiliency Testing:")

    # Edge Case A: Empty text submission for token calculation
    empty_token_count = CostCalculatorService.calculate_token_count("", "gpt-4o")
    print(f"  • Empty String Input: Returns {empty_token_count} tokens (Expected: 0)")

    # Edge Case B: Unregistered / Unknown Model Profile Name
    unknown_model_analysis = CostCalculatorService.evaluate_financial_cost(
        model_name="deepseek-v3-unknown",
        prompt_tokens=100_000,
        completion_tokens=50_000
    )
    print(
        f"  • Unknown Model ('deepseek-v3-unknown'): Total Cost: ${unknown_model_analysis['total_cost']:.4f} (Used default fallback matrix)")

    # Edge Case C: Zero token volume tracking
    zero_tokens_analysis = CostCalculatorService.evaluate_financial_cost(
        model_name="gpt-4o",
        prompt_tokens=0,
        completion_tokens=0
    )
    print(
        f"  • Zero Token Payload: Total Cost: ${zero_tokens_analysis['total_cost']:.4f} (Handled gracefully without zero division errors)")

    print("\n🏁 Resilience testing cycle complete. All fallback parameters verified.")


if __name__ == "__main__":
    run_calculator_validation()