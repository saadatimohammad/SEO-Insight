import math
from unittest.mock import patch

import numpy as np
import pandas as pd

from config.settings import (
    DATASETS,
    PROJECT_ROOT,
    load_config,
)

from src.data.schemas import col

from src.analysis.seo_opportunities.ctr import core

from src.analysis.seo_opportunities.ctr.url_quality import (
    URLPolicy,
    filter_urls,
)

from src.analysis.seo_opportunities.ctr.prioritization import (
    combine_ctr_estimates,
)


EVALUATION_DAYS = 30

METHODS = {
    "STAT_01": "Current weighted benchmark",
    "STAT_02": "Higher CTR peers",
    "STAT_03": "Higher CTR peers with better positions",
    "STAT_04": "Higher CTR peers with equal or worse positions",
    "STAT_05": "Weighted 75th percentile",
}

ORIGINAL_ESTIMATOR = core.estimate_expected_ctr

OUTPUT_DIR = (
    PROJECT_ROOT
    / "temp"
    / "rev_04_statistical_comparison"
)


# Return an empty benchmark when no valid peers are available.
def empty_benchmark():
    return {
        "expected_ctr": float("nan"),
        "benchmark_effective_pages": 0.0,
        "benchmark_ctr_low": float("nan"),
        "benchmark_ctr_high": float("nan"),
    }


# Calculate a weighted empirical quantile.
def weighted_quantile(values, weights, quantile):
    order = np.argsort(values)

    values = values[order]
    weights = weights[order]

    cumulative_weights = np.cumsum(weights)

    cutoff = quantile * cumulative_weights[-1]

    index = np.searchsorted(
        cumulative_weights,
        cutoff,
        side="left",
    )

    index = min(index, len(values) - 1)

    return float(values[index])


# Create an experimental benchmark estimator.
def create_estimator(method, actual_ctr_by_page):

    # Estimate expected CTR using the selected peer strategy.
    def estimator(
        target_page,
        target_position,
        history,
        bandwidth,
    ):
        if method == "STAT_01":
            return ORIGINAL_ESTIMATOR(
                target_page,
                target_position,
                history,
                bandwidth,
            )

        page_col = col("landing_page")
        position_col = col("position")
        impressions_col = col("impressions")
        clicks_col = col("clicks")

        peers = history.loc[
            history[page_col].ne(target_page)
            & history[impressions_col].gt(0)
        ].copy()

        if peers.empty:
            return empty_benchmark()

        if method in (
            "STAT_02",
            "STAT_03",
            "STAT_04",
        ):
            actual_ctr = actual_ctr_by_page.get(
                target_page,
                float("nan"),
            )

            if not math.isfinite(actual_ctr):
                return empty_benchmark()

            peer_ctr = (
                peers[clicks_col]
                / peers[impressions_col]
            )

            peers = peers.loc[
                peer_ctr.gt(actual_ctr)
            ]

            if method == "STAT_03":
                peers = peers.loc[
                    peers[position_col].lt(
                        target_position
                    )
                ]

            elif method == "STAT_04":
                peers = peers.loc[
                    peers[position_col].ge(
                        target_position
                    )
                ]

            return ORIGINAL_ESTIMATOR(
                target_page,
                target_position,
                peers,
                bandwidth,
            )

        if method != "STAT_05":
            raise ValueError(
                f"Unknown statistical method: {method}"
            )

        if (
            bandwidth is None
            or not math.isfinite(bandwidth)
            or bandwidth <= 0
        ):
            return empty_benchmark()

        positions = peers[
            position_col
        ].to_numpy(dtype=float)

        impressions = peers[
            impressions_col
        ].to_numpy(dtype=float)

        clicks = peers[
            clicks_col
        ].to_numpy(dtype=float)

        rates = clicks / impressions

        distances = (
            positions - target_position
        ) / bandwidth

        kernels = np.exp(
            -0.5 * distances ** 2
        )

        weights = kernels * impressions

        valid = (
            np.isfinite(rates)
            & np.isfinite(weights)
            & (weights > 0)
            & (rates >= 0)
            & (rates <= 1)
        )

        rates = rates[valid]
        weights = weights[valid]

        if len(rates) == 0:
            return empty_benchmark()

        total_weight = weights.sum()

        if total_weight <= 0:
            return empty_benchmark()

        effective_pages = float(
            total_weight ** 2
            / np.dot(weights, weights)
        )

        expected_ctr = weighted_quantile(
            rates,
            weights,
            0.75,
        )

        # Reuse the original mean-based evidence bounds.
        # These are not confidence bounds for the quantile.
        original = ORIGINAL_ESTIMATOR(
            target_page,
            target_position,
            peers,
            bandwidth,
        )

        return {
            "expected_ctr": expected_ctr,
            "benchmark_effective_pages": effective_pages,
            "benchmark_ctr_low": original[
                "benchmark_ctr_low"
            ],
            "benchmark_ctr_high": original[
                "benchmark_ctr_high"
            ],
        }

    return estimator


# Load the prepared dataset and current project settings.
def prepare_experiment():
    settings = load_config()[
        "ctr_opportunities"
    ]

    source = DATASETS["pages"][
        "cleaned_path"
    ]

    if not source.is_file():
        raise FileNotFoundError(
            f"Prepared dataset not found: {source}"
        )

    pages = pd.read_csv(
        source,
        parse_dates=[col("date")],
        encoding="utf-8",
    )

    url_settings = settings.get(
        "url_quality",
        {},
    )

    policy = URLPolicy(
        **{
            key: value
            for key, value in url_settings.items()
            if key in URLPolicy.__dataclass_fields__
        }
    )

    validated, _ = filter_urls(
        core.validate_pages(pages),
        col("landing_page"),
        policy,
    )

    _, evaluation, start, end = (
        core.split_periods(
            validated,
            EVALUATION_DAYS,
        )
    )

    current_pages = core.aggregate_pages(
        evaluation
    )

    actual_ctr_by_page = (
        current_pages
        .set_index(col("landing_page"))[
            col("ctr")
        ]
        .to_dict()
    )

    print(
        f"Evaluation period: "
        f"{start.date()} to {end.date()}"
    )

    print(
        f"Evaluation pages: "
        f"{len(current_pages):,}"
    )

    return (
        pages,
        settings,
        policy,
        actual_ctr_by_page,
    )


# Apply the existing statistical opportunity criteria.
def apply_eligibility(analysis, settings):
    result = analysis.copy()

    # Disable the other two methods for this experiment.
    result["historical_expected_ctr"] = np.nan
    result["historical_impression_coverage"] = 0.0

    result["ml_expected_ctr"] = np.nan
    result["ml_impression_coverage"] = 0.0

    return combine_ctr_estimates(
        result,
        minimum_effective_peers=float(
            settings.get(
                "minimum_effective_peers",
                3,
            )
        ),
        relative_threshold=float(
            settings[
                "minimum_potential_clicks_ratio"
            ]
        ),
        absolute_threshold=settings[
            "minimum_potential_clicks_absolute"
        ],
        minimum_ctr_improvement=float(
            settings[
                "minimum_ctr_improvement"
            ]
        ),
    )


# Run one statistical benchmark experiment.
def run_method(
    method,
    pages,
    settings,
    policy,
    actual_ctr_by_page,
):
    estimator = create_estimator(
        method,
        actual_ctr_by_page,
    )

    with patch.object(
        core,
        "estimate_expected_ctr",
        new=estimator,
    ):
        analysis = core.analyze_ctr_opportunities(
            pages,
            evaluation_days=EVALUATION_DAYS,
            page_type_patterns=settings.get(
                "page_type_patterns"
            ),
            minimum_effective_peers=float(
                settings.get(
                    "minimum_effective_peers",
                    3,
                )
            ),
            minimum_historical_impressions=int(
                settings.get(
                    "minimum_historical_impressions",
                    10,
                )
            ),
            url_policy=policy,
        )

    result = apply_eligibility(
        analysis,
        settings,
    )

    result["experiment_method"] = method

    return result


# Summarize coverage and opportunity metrics.
def summarize_method(method, result):
    eligible = result.loc[
        result["statistical_eligible"]
    ]

    valid = result[
        "statistical_expected_ctr"
    ].between(0.0, 1.0)

    ctr_gap = (
        eligible["statistical_expected_ctr"]
        - eligible["CTR"]
    )

    return {
        "method": method,
        "description": METHODS[method],
        "analyzed_pages": len(result),
        "valid_benchmarks": int(valid.sum()),
        "eligible_pages": len(eligible),
        "potential_extra_clicks": (
            eligible[
                "statistical_potential_clicks"
            ].sum()
        ),
        "mean_effective_peers": (
            eligible[
                "benchmark_effective_pages"
            ].mean()
        ),
        "median_effective_peers": (
            eligible[
                "benchmark_effective_pages"
            ].median()
        ),
        "mean_ctr_gap_pp": (
            ctr_gap.mean() * 100
        ),
        "median_ctr_gap_pp": (
            ctr_gap.median() * 100
        ),
        "same_type_opportunities": int(
            eligible["reference_model"]
            .eq("same_type")
            .sum()
        ),
        "general_opportunities": int(
            eligible["reference_model"]
            .eq("general")
            .sum()
        ),
    }


# Compare opportunity overlap between all methods.
def compare_overlap(opportunity_sets):
    rows = []

    for method_a, pages_a in (
        opportunity_sets.items()
    ):
        for method_b, pages_b in (
            opportunity_sets.items()
        ):
            shared = pages_a & pages_b
            union = pages_a | pages_b

            rows.append(
                {
                    "method_a": method_a,
                    "method_b": method_b,
                    "shared_pages": len(shared),
                    "only_method_a": len(
                        pages_a - pages_b
                    ),
                    "only_method_b": len(
                        pages_b - pages_a
                    ),
                    "union_pages": len(union),
                    "jaccard_similarity": (
                        len(shared) / len(union)
                        if union
                        else 1.0
                    ),
                }
            )

    return pd.DataFrame(rows)


# Execute all statistical benchmark experiments.
def main():
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    (
        pages,
        settings,
        policy,
        actual_ctr_by_page,
    ) = prepare_experiment()

    summaries = []
    opportunity_sets = {}
    all_results = []

    for method, description in METHODS.items():
        print(
            f"\nRunning {method}: {description}"
        )

        result = run_method(
            method,
            pages,
            settings,
            policy,
            actual_ctr_by_page,
        )

        eligible = result.loc[
            result["statistical_eligible"]
        ].copy()

        opportunity_sets[method] = set(
            eligible[col("landing_page")]
        )

        summary = summarize_method(
            method,
            result,
        )

        summaries.append(summary)
        all_results.append(result)

        result.to_csv(
            OUTPUT_DIR / f"{method}_all_pages.csv",
            index=False,
        )

        eligible.to_csv(
            OUTPUT_DIR / f"{method}_opportunities.csv",
            index=False,
        )

        print(
            f"Eligible pages: "
            f"{summary['eligible_pages']:,}"
        )

        print(
            f"Potential extra clicks: "
            f"{summary['potential_extra_clicks']:,.2f}"
        )

    summary_df = pd.DataFrame(summaries)

    baseline = opportunity_sets["STAT_01"]

    for index, row in summary_df.iterrows():
        method = row["method"]
        current = opportunity_sets[method]

        other_pages = set()

        for other_method, urls in (
            opportunity_sets.items()
        ):
            if other_method != method:
                other_pages.update(urls)

        summary_df.loc[
            index,
            "shared_with_baseline",
        ] = len(current & baseline)

        summary_df.loc[
            index,
            "new_vs_baseline",
        ] = len(current - baseline)

        summary_df.loc[
            index,
            "lost_vs_baseline",
        ] = len(baseline - current)

        summary_df.loc[
            index,
            "exclusive_pages",
        ] = len(current - other_pages)

    overlap_df = compare_overlap(
        opportunity_sets
    )

    combined_df = pd.concat(
        all_results,
        ignore_index=True,
    )

    summary_df.to_csv(
        OUTPUT_DIR / "summary.csv",
        index=False,
    )

    overlap_df.to_csv(
        OUTPUT_DIR / "overlap.csv",
        index=False,
    )

    combined_df.to_csv(
        OUTPUT_DIR / "all_method_results.csv",
        index=False,
    )

    print("\n" + "=" * 80)
    print("STATISTICAL BENCHMARK COMPARISON")
    print("=" * 80)

    display_columns = [
        "method",
        "analyzed_pages",
        "valid_benchmarks",
        "eligible_pages",
        "potential_extra_clicks",
        "median_effective_peers",
        "mean_ctr_gap_pp",
        "shared_with_baseline",
        "new_vs_baseline",
        "lost_vs_baseline",
        "exclusive_pages",
    ]

    print(
        summary_df[display_columns]
        .round(3)
        .to_string(index=False)
    )

    print("\nOpportunity overlap:")

    print(
        overlap_df.pivot(
            index="method_a",
            columns="method_b",
            values="shared_pages",
        ).to_string()
    )

    print(
        f"\nResults saved to: {OUTPUT_DIR}"
    )


if __name__ == "__main__":
    main()