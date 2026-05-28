# tests/test_drift_detector.py
from app.services.drift_detector import DriftDetectorService


def run_drift_validation():
    print("🧪 Booting Mathematical Drift Analyzer Verification...\n")

    # Baseline data: Historical hallucination scores (low scores are good, near 0.1)
    historical_baseline = [0.12, 0.09, 0.15, 0.11, 0.08, 0.14, 0.10, 0.13, 0.07, 0.11]

    # Case A: Nominal state (New test batch stays stable)
    stable_window = [0.11, 0.13, 0.10]
    nominal_analysis = DriftDetectorService.analyze_metric_degradation(stable_window, historical_baseline)

    print("🟢 [Test Case A] Stable/Nominal Run Performance:")
    print(f"  • Status: {nominal_analysis['status']} | Drift Detected: {nominal_analysis['drift_detected']}")
    print(
        f"  • Baseline Avg: {nominal_analysis['baseline_average']} | Current Window Avg: {nominal_analysis['current_window_average']} | Z-Score: {nominal_analysis['calculated_z_score']}\n")

    # Case B: Degraded state (Hallucinations spike to 0.55 due to prompt drift or model changes)
    degraded_window = [0.12, 0.35, 0.55]
    degraded_analysis = DriftDetectorService.analyze_metric_degradation(degraded_window, historical_baseline)

    print("🔴 [Test Case B] Degraded/Anomalous Hallucination Spike Run:")
    print(f"  • Status: {degraded_analysis['status']} | Drift Detected: {degraded_analysis['drift_detected']}")
    print(
        f"  • Baseline Avg: {degraded_analysis['baseline_average']} | Current Window Avg: {degraded_analysis['current_window_average']} | Z-Score: {degraded_analysis['calculated_z_score']}")


if __name__ == "__main__":
    run_drift_validation()