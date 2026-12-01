
import math

import numpy as np
import pandas as pd


# Validate the requested share of eligible potential clicks.
def validate_coverage_target(value):
    if type(value) not in (float, int) or not math.isfinite(value) or not 0 < value <= 1:
        raise ValueError(
            "ctr_opportunities.coverage_target must be greater than 0 and at most 1."
        )

    return float(value)


# Calculate the effective minimum click potential for each page type.
def calculate_minimum_potential_clicks(
    analysis,
    relative_threshold,
    absolute_threshold,
):

    if (
        type(relative_threshold) not in (int, float)
        or not math.isfinite(relative_threshold)
        or not 0 < relative_threshold <= 1
    ):
        raise ValueError(
            "Relative threshold must be greater than 0 and at most 1."
        )

    if (
        type(absolute_threshold) is not int
        or absolute_threshold < 1
    ):
        raise ValueError(
            "Absolute threshold must be a positive integer."
        )

    clicks = pd.to_numeric(
        analysis["clicks"],
        errors="coerce",
    )

    valid_clicks = clicks.where(
        np.isfinite(clicks) & clicks.ge(0),
        0.0,
    )

    page_types = analysis["page_type"].fillna("other")

    page_type_clicks = valid_clicks.groupby(
        page_types
    ).transform("sum")

    minimum_potential = np.ceil(
        page_type_clicks * relative_threshold
    ).clip(lower=absolute_threshold)

    return minimum_potential.astype(int)


# Select the smallest valid CTR estimate that meets all opportunity thresholds.
def combine_ctr_estimates(
    analysis,
    minimum_effective_peers=3.0,
    *,
    relative_threshold,
    absolute_threshold,
    minimum_ctr_improvement,
):

    if (
        type(minimum_ctr_improvement) not in (int, float)
        or not math.isfinite(minimum_ctr_improvement)
        or not 0 <= minimum_ctr_improvement <= 1
    ):
        raise ValueError(
            "Minimum CTR improvement must be between 0 and 1."
        )

    required_columns = {
        "page_type",
        "CTR",
        "impressions",
        "clicks",
        "avg_position",
        "expected_ctr",
        "evidence_of_gap",
        "benchmark_effective_pages",
        "potential_clicks",
        "opportunity_status",
        "historical_expected_ctr",
        "historical_impression_coverage",
        "ml_expected_ctr",
        "ml_impression_coverage",
    }

    missing_columns = required_columns - set(analysis.columns)

    if missing_columns:
        raise ValueError(
            f"Missing CTR estimation columns: {sorted(missing_columns)}"
        )

    result = analysis.copy()

    # Preserve the original statistical diagnostics.
    result["statistical_expected_ctr"] = result["expected_ctr"]

    result["statistical_evidence_of_gap"] = result[
        "evidence_of_gap"
    ]

    result["statistical_potential_clicks"] = result[
        "potential_clicks"
    ]

    result["statistical_opportunity_status"] = result[
        "opportunity_status"
    ]

    actual_ctr = pd.to_numeric(
        result["CTR"],
        errors="coerce",
    )

    impressions = pd.to_numeric(
        result["impressions"],
        errors="coerce",
    )

    clicks = pd.to_numeric(
        result["clicks"],
        errors="coerce",
    )

    position = pd.to_numeric(
        result["avg_position"],
        errors="coerce",
    )

    # Apply shared numerical validity and position requirements.
    valid_page = (
        np.isfinite(actual_ctr)
        & actual_ctr.between(0.0, 1.0)
        & np.isfinite(impressions)
        & impressions.gt(0)
        & np.isfinite(clicks)
        & clicks.ge(0)
        & clicks.le(impressions)
        & np.isfinite(position)
        & position.between(1.0, 15.0)
    )

    statistical_ctr = pd.to_numeric(
        result["statistical_expected_ctr"],
        errors="coerce",
    )

    historical_ctr = pd.to_numeric(
        result["historical_expected_ctr"],
        errors="coerce",
    )

    ml_ctr = pd.to_numeric(
        result["ml_expected_ctr"],
        errors="coerce",
    )

    effective_peers = pd.to_numeric(
        result["benchmark_effective_pages"],
        errors="coerce",
    )

    historical_coverage = pd.to_numeric(
        result["historical_impression_coverage"],
        errors="coerce",
    )

    ml_coverage = pd.to_numeric(
        result["ml_impression_coverage"],
        errors="coerce",
    )

    # Calculate the effective minimum potential for each page.
    minimum_potential = calculate_minimum_potential_clicks(
        result,
        relative_threshold=relative_threshold,
        absolute_threshold=absolute_threshold,
    )

    result["minimum_potential_clicks"] = minimum_potential

    result["minimum_ctr_improvement"] = minimum_ctr_improvement

    # Calculate absolute CTR improvements independently for each method.
    statistical_gap = statistical_ctr - actual_ctr

    historical_gap = historical_ctr - actual_ctr

    ml_gap = ml_ctr - actual_ctr

    # Calculate additional click potential independently for each method.
    statistical_potential = (
        impressions * statistical_ctr - clicks
    )

    historical_potential = (
        impressions * historical_ctr - clicks
    )

    ml_potential = (
        impressions * ml_ctr - clicks
    )

    # Allow negligible floating-point differences at threshold boundaries.
    ctr_tolerance = 1e-12
    click_tolerance = 1e-9

    # Validate statistical opportunities independently.
    statistical_eligible = (
        valid_page
        & np.isfinite(statistical_ctr)
        & statistical_ctr.between(0.0, 1.0)
        & statistical_ctr.gt(actual_ctr)
        & result["statistical_evidence_of_gap"].eq(True)
        & np.isfinite(effective_peers)
        & effective_peers.ge(minimum_effective_peers)
        & statistical_gap.ge(
            minimum_ctr_improvement - ctr_tolerance
        )
        & statistical_potential.ge(
            minimum_potential - click_tolerance
        )
    )

    # Validate historical opportunities independently.
    historical_eligible = (
        valid_page
        & np.isfinite(historical_ctr)
        & historical_ctr.between(0.0, 1.0)
        & historical_ctr.gt(actual_ctr)
        & historical_coverage.eq(1.0)
        & historical_gap.ge(
            minimum_ctr_improvement - ctr_tolerance
        )
        & historical_potential.ge(
            minimum_potential - click_tolerance
        )
    )

    # Validate machine learning opportunities independently.
    ml_eligible = (
        valid_page
        & np.isfinite(ml_ctr)
        & ml_ctr.between(0.0, 1.0)
        & ml_ctr.gt(actual_ctr)
        & ml_coverage.eq(1.0)
        & ml_gap.ge(
            minimum_ctr_improvement - ctr_tolerance
        )
        & ml_potential.ge(
            minimum_potential - click_tolerance
        )
    )

    result["statistical_eligible"] = statistical_eligible
    result["historical_eligible"] = historical_eligible
    result["ml_eligible"] = ml_eligible

    # Retain only estimates that satisfy all eligibility requirements.
    candidates = pd.DataFrame(
        {
            "Statistical": statistical_ctr.where(
                statistical_eligible
            ),
            "Historical": historical_ctr.where(
                historical_eligible
            ),
            "Machine Learning": ml_ctr.where(
                ml_eligible
            ),
        },
        index=result.index,
    )

    has_opportunity = candidates.notna().any(axis=1)

    # Select the smallest eligible expected CTR.
    result["expected_ctr"] = candidates.min(axis=1)

    result["estimation_method"] = pd.Series(
        None,
        index=result.index,
        dtype=object,
    )

    result.loc[
        has_opportunity,
        "estimation_method",
    ] = candidates.loc[
        has_opportunity
    ].idxmin(axis=1)

    # Calculate the selected CTR gap and additional click potential.
    result["ctr_gap"] = (
        result["expected_ctr"] - actual_ctr
    )

    result["potential_clicks"] = (
        impressions * result["expected_ctr"] - clicks
    ).clip(lower=0.0).where(
        has_opportunity,
        0.0,
    )

    # Keep combined eligibility separate from statistical evidence.
    result["combined_eligible"] = (
        has_opportunity
        & result["potential_clicks"].ge(
            minimum_potential - click_tolerance
        )
        & result["ctr_gap"].ge(
            minimum_ctr_improvement - ctr_tolerance
        )
    )

    result["opportunity_status"] = "review"

    result.loc[
        position.gt(15),
        "opportunity_status",
    ] = "outside_ctr_focus"

    result.loc[
        result["combined_eligible"]
        & position.le(10),
        "opportunity_status",
    ] = "primary"

    result.loc[
        result["combined_eligible"]
        & position.gt(10)
        & position.le(15),
        "opportunity_status",
    ] = "conditional"

    return result


# Rank all eligible opportunities without an automatic coverage cutoff.
def select_opportunities(analysis, coverage_target=0.80):

    # Use combined eligibility when multiple estimates are available.
    if "combined_eligible" in analysis.columns:

        eligibility = analysis["combined_eligible"].eq(True)

    else:

        # Preserve the existing statistical-only selection for device reports.
        eligibility = (
            analysis["opportunity_status"].isin(
                ["primary", "conditional"]
            )
            & analysis["evidence_of_gap"].eq(True)
        )

    eligible = analysis.loc[
        eligibility
        & pd.to_numeric(
            analysis["potential_clicks"],
            errors="coerce",
        ).gt(0)
    ].copy()

    eligible = eligible.sort_values(
        ["potential_clicks", "landing_page"],
        ascending=[False, True],
        kind="stable",
    )

    total = float(
        eligible["potential_clicks"].sum()
    )

    eligible["cumulative_potential_clicks"] = (
        eligible["potential_clicks"].cumsum()
    )

    eligible["cumulative_coverage"] = (
        eligible["cumulative_potential_clicks"] / total
        if total > 0
        else 0.0
    )

    eligible["priority_rank"] = range(
        1,
        len(eligible) + 1,
    )

    # Report every eligible opportunity.
    selected = eligible.copy()

    return eligible, selected


# Summarize the selection without losing the distinction between analyzed and actionable pages.
def build_summary(
    analysis,
    eligible,
    selected,
    coverage_target,
    evaluation_days,
):

    total = float(
        eligible["potential_clicks"].sum()
    )

    selected_potential = float(
        selected["potential_clicks"].sum()
    )

    result = {
        "evaluation_days": evaluation_days,
        "evaluation_start": (
            analysis["evaluation_start"].iloc[0]
            if not analysis.empty
            else None
        ),
        "evaluation_end": (
            analysis["evaluation_end"].iloc[0]
            if not analysis.empty
            else None
        ),
        "training_pages": (
            int(analysis["training_pages"].iloc[0])
            if not analysis.empty
            else 0
        ),
        "historical_start": (
            analysis["historical_start"].iloc[0]
            if not analysis.empty
            and "historical_start" in analysis
            else None
        ),
        "historical_end": (
            analysis["historical_end"].iloc[0]
            if not analysis.empty
            and "historical_end" in analysis
            else None
        ),
        "analyzed_pages": len(analysis),
        "eligible_pages": len(eligible),
        "selected_pages": len(selected),
        "not_selected_eligible_pages": (
            len(eligible) - len(selected)
        ),
        "eligible_potential_clicks": total,
        "selected_potential_clicks": selected_potential,
        "coverage_target": None,
        "achieved_coverage": (
            selected_potential / total
            if total
            else 0.0
        ),
    }

    for threshold in (0.80, 0.90, 0.95):

        key = f"pages_for_{int(threshold * 100)}pct"

        result[key] = (
            int(
                eligible["cumulative_coverage"].searchsorted(
                    threshold,
                    side="left",
                ) + 1
            )
            if total
            else 0
        )

    return result
