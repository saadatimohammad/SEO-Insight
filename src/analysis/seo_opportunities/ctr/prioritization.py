import math

import pandas as pd


# Validate the requested share of eligible potential clicks.
def validate_coverage_target(value):
    if type(value) not in (float, int) or not math.isfinite(value) or not 0 < value <= 1:
        raise ValueError("ctr_opportunities.coverage_target must be greater than 0 and at most 1.")
    return float(value)


# Select the smallest prefix of eligible pages reaching the coverage target.
def select_opportunities(analysis, coverage_target=0.80):
    eligible = analysis.loc[
        analysis["opportunity_status"].isin(["primary", "conditional"])
        & analysis["evidence_of_gap"].eq(True)
        & pd.to_numeric(analysis["potential_clicks"], errors="coerce").gt(0)
    ].copy()
    eligible = eligible.sort_values(["potential_clicks", "landing_page"], ascending=[False, True], kind="stable")
    total = float(eligible["potential_clicks"].sum())
    eligible["cumulative_potential_clicks"] = eligible["potential_clicks"].cumsum()
    eligible["cumulative_coverage"] = eligible["cumulative_potential_clicks"] / total if total > 0 else 0.0
    eligible["priority_rank"] = range(1, len(eligible) + 1)
    selected = eligible.copy()  # All eligible opportunities are reported; no automatic coverage cutoff.
    return eligible, selected


# Summarize the selection without losing the distinction between analyzed and actionable pages.
def build_summary(analysis, eligible, selected, coverage_target, evaluation_days):
    total = float(eligible["potential_clicks"].sum())
    selected_potential = float(selected["potential_clicks"].sum())
    result = {
        "evaluation_days": evaluation_days,
        "evaluation_start": analysis["evaluation_start"].iloc[0] if not analysis.empty else None,
        "evaluation_end": analysis["evaluation_end"].iloc[0] if not analysis.empty else None,
        "training_pages": int(analysis["training_pages"].iloc[0]) if not analysis.empty else 0,
        "historical_start": analysis["historical_start"].iloc[0] if not analysis.empty and "historical_start" in analysis else None,
        "historical_end": analysis["historical_end"].iloc[0] if not analysis.empty and "historical_end" in analysis else None,
        "analyzed_pages": len(analysis),
        "eligible_pages": len(eligible),
        "selected_pages": len(selected),
        "not_selected_eligible_pages": len(eligible) - len(selected),
        "eligible_potential_clicks": total,
        "selected_potential_clicks": selected_potential,
        "coverage_target": None,
        "achieved_coverage": selected_potential / total if total else 0.0,
    }
    for threshold in (0.80, 0.90, 0.95):
        key = f"pages_for_{int(threshold * 100)}pct"
        result[key] = int(eligible["cumulative_coverage"].searchsorted(threshold, side="left") + 1) if total else 0
    return result
