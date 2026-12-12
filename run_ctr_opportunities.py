
import argparse
from pathlib import Path
import pandas as pd

from config.settings import (
    get_report_language,
    get_effective_config,
)

from config.settings import (
    DATASETS,
    PROJECT_ROOT,
    validate_ratio,
)

from src.analysis.seo_opportunities.ctr.core import (
    analyze_ctr_opportunities,
    validate_evaluation_days,
    remove_fragment_urls,
)

from src.analysis.seo_opportunities.ctr.prioritization import (
    build_summary,
    select_opportunities,
    combine_ctr_estimates,
)

from src.analysis.seo_opportunities.ctr.reporting import (
    write_ctr_workbook,
)

from src.data.schemas import col

from src.analysis.seo_opportunities.ctr.url_quality import (
    URLPolicy,
    filter_urls,
)

from run_ctr_ml import main as run_ctr_ml


# Load raw GSC device exports or canonical device-date CSV files.
def load_device_csv(paths):

    frames = []

    aliases = {
        "Landing Page": "landing_page",
        "Date": "date",
        "Device Category": "device_category",
        "Impressions": "impressions",
        "Url Clicks": "clicks",
        "URL CTR": "CTR",
        "Average Position": "avg_position",
    }

    for path in paths:

        frame = pd.read_csv(
            path,
            encoding="utf-8-sig",
        )

        frame = frame.rename(columns=aliases)

        required = {
            "landing_page",
            "date",
            "device_category",
            "impressions",
            "clicks",
            "avg_position",
        }

        if not required.issubset(frame.columns):

            raise ValueError(
                f"Device file missing columns: "
                f"{required - set(frame.columns)}"
            )

        frame["date"] = pd.to_datetime(
            frame["date"],
            format="mixed",
            errors="raise",
        )

        frame["device_category"] = (
            frame["device_category"]
            .astype(str)
            .str.lower()
        )

        frame["CTR"] = (
            frame["clicks"]
            / frame["impressions"].replace(
                0,
                float("nan"),
            )
        )

        frames.append(frame)

    if not frames:
        return None

    result = pd.concat(
        frames,
        ignore_index=True,
    )

    # Prevent duplicated export rows from inflating metrics.
    if result.duplicated([
        "landing_page",
        "date",
        "device_category",
    ]).any():

        raise ValueError(
            "Duplicate URL/date/device keys across device files"
        )

    return result


# Attach historical and ML estimates without changing statistical results.
def attach_ml_predictions(
    analysis: pd.DataFrame,
    ml_predictions: pd.DataFrame,
) -> pd.DataFrame:

    prediction_columns = [
        "landing_page",
        "evaluation_impressions",
        "ml_expected_ctr",
        "ml_covered_actual_ctr",
        "ml_impression_coverage",
        "ml_ctr_difference",
        "ml_estimated_click_gap",
        "historical_expected_ctr",
        "historical_expected_clicks",
        "historical_covered_impressions",
        "historical_covered_clicks",
        "historical_impression_coverage",
        "historical_estimated_click_gap",
    ]

    missing_columns = (
        set(prediction_columns)
        - set(ml_predictions.columns)
    )

    if missing_columns:

        raise ValueError(
            f"Missing CTR prediction columns: "
            f"{sorted(missing_columns)}"
        )

    original_attrs = analysis.attrs.copy()

    if analysis.empty:

        result = analysis.copy()

        for column in prediction_columns[2:]:
            result[column] = pd.Series(
                index=result.index,
                dtype=float,
            )

        return result

    result = analysis.merge(
        ml_predictions[prediction_columns],
        on="landing_page",
        how="left",
        validate="one_to_one",
        sort=False,
    )

    if len(result) != len(analysis):

        raise ValueError(
            "Prediction merge changed the number of analyzed pages."
        )

    if result["evaluation_impressions"].isna().any():

        raise ValueError(
            "Some analyzed pages are missing from prediction results."
        )

    if not result["impressions"].eq(
        result["evaluation_impressions"]
    ).all():

        raise ValueError(
            "Statistical and prediction evaluation impressions "
            "do not match."
        )

    result = result.drop(
        columns=["evaluation_impressions"]
    )

    result.attrs = original_attrs

    return result


# Analyze prepared pages and optionally supplied device exports.
def main(
    device_csv_paths=None,
    user_settings=None,
    ml_predictions=None,
):

    if device_csv_paths is None:

        parser = argparse.ArgumentParser(
            description="Generate CTR opportunity workbook"
        )

        parser.add_argument(
            "--device-csv",
            nargs="*",
            default=[],
            help="One or more GSC device-by-page-by-date CSV exports",
        )

        device_csv_paths = (
            parser.parse_args().device_csv
        )

    if user_settings is None:

        from src.user_inputs import load_user_settings

        user_settings = load_user_settings(
            PROJECT_ROOT / "User_Inputs.xlsx"
        )

    effective_config = get_effective_config(
        user_settings=user_settings,
    )

    settings = effective_config.get(
        "ctr_opportunities",
        {},
    )

    days = validate_evaluation_days(
        user_settings.analysis_period_days
    )

    # The user chooses their own cumulative coverage cutoff.
    target = None

    language = get_report_language(effective_config)

    minimum_effective_peers = float(
        settings.get("minimum_effective_peers", 3)
    )

    minimum_historical_impressions = int(
        settings.get("minimum_historical_impressions", 10)
    )

    # Load and validate the configured minimum click potential ratio.
    minimum_potential_clicks_ratio = validate_ratio(
        settings["minimum_potential_clicks_ratio"],
        "ctr_opportunities.minimum_potential_clicks_ratio",
    )

    if minimum_potential_clicks_ratio <= 0:

        raise ValueError(
            "ctr_opportunities.minimum_potential_clicks_ratio "
            "must be greater than 0."
        )

    # Load and validate the absolute minimum click potential.
    minimum_potential_clicks_absolute = settings[
        "minimum_potential_clicks_absolute"
    ]

    if (
        type(minimum_potential_clicks_absolute) is not int
        or minimum_potential_clicks_absolute < 1
    ):

        raise ValueError(
            "ctr_opportunities.minimum_potential_clicks_absolute "
            "must be a positive integer."
        )

    # Load and validate the minimum absolute CTR improvement.
    minimum_ctr_improvement = validate_ratio(
        settings["minimum_ctr_improvement"],
        "ctr_opportunities.minimum_ctr_improvement",
    )

    source = DATASETS["pages"]["cleaned_path"]

    if not source.is_file():

        raise FileNotFoundError(
            f"Prepared pages dataset not found: {source}"
        )

    pages = pd.read_csv(
        source,
        parse_dates=[col("date")],
        encoding="utf-8",
    )

    patterns = settings.get(
        "page_type_patterns"
    )

    url_settings = settings.get(
        "url_quality",
        {},
    )

    policy = URLPolicy(**{
        key: value
        for key, value in url_settings.items()
        if key in URLPolicy.__dataclass_fields__
    })

    _, url_audit = filter_urls(
        pages,
        col("landing_page"),
        policy,
    )

    print(
        f"URL quality: "
        f"{url_audit['retained_rows']:,} / "
        f"{url_audit['input_rows']:,} rows retained"
    )

    print(
        f"URL exclusions: "
        f"{url_audit['excluded_by_reason']}"
    )

    if url_audit["canonical_key_collisions"]:

        print(
            f"WARNING: "
            f"{url_audit['canonical_key_collisions']} "
            "URL canonical-key collisions detected; "
            "variants have NOT been merged."
        )

    # Generate the statistical CTR analysis.
    analysis = analyze_ctr_opportunities(
        pages,
        days,
        page_type_patterns=patterns,
        minimum_effective_peers=minimum_effective_peers,
        minimum_historical_impressions=minimum_historical_impressions,
        url_policy=policy,
    )

    # Generate shared predictions only when they are not supplied.
    if ml_predictions is None:

        ml_predictions = run_ctr_ml(
            user_settings=user_settings,
        )

    # Attach historical and machine learning estimates.
    analysis = attach_ml_predictions(
        analysis,
        ml_predictions,
    )

    print(
        f"Analyzed pages with historical estimates: "
        f"{analysis['historical_expected_ctr'].notna().sum():,}"
    )

    print(
        f"Analyzed pages with ML estimates: "
        f"{analysis['ml_expected_ctr'].notna().sum():,}"
    )

    # Evaluate all three estimation methods independently.
    analysis = combine_ctr_estimates(
        analysis,
        minimum_effective_peers=minimum_effective_peers,
        relative_threshold=minimum_potential_clicks_ratio,
        absolute_threshold=minimum_potential_clicks_absolute,
        minimum_ctr_improvement=minimum_ctr_improvement,
    )

    # Report the configured opportunity thresholds.
    print(
        f"\nMinimum potential clicks ratio: "
        f"{minimum_potential_clicks_ratio:.4%}"
    )

    print(
        f"Absolute minimum potential clicks: "
        f"{minimum_potential_clicks_absolute:,}"
    )

    print(
        f"Minimum CTR improvement: "
        f"{minimum_ctr_improvement * 100:g} percentage points"
    )

    print("\nEffective minimum potential clicks by page type:")

    page_type_thresholds = (
        analysis.groupby(
            "page_type",
            dropna=False,
        )["minimum_potential_clicks"]
        .first()
        .sort_index()
    )

    for page_type, threshold in page_type_thresholds.items():

        print(
            f"  {page_type}: "
            f"{int(threshold):,} clicks"
        )

    print("\nEligible opportunities by estimation method:")

    for label, column in (
        ("Statistical", "statistical_eligible"),
        ("Historical", "historical_eligible"),
        ("Machine Learning", "ml_eligible"),
    ):

        print(
            f"  {label}: "
            f"{analysis[column].sum():,}"
        )

    # Export all analyzed pages, including all estimation diagnostics.
    csv_output = (
        PROJECT_ROOT
        / "reports"
        / "seo_opportunities"
        / "ctr_opportunities.csv"
    )

    csv_output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    if user_settings.export_ctr_csv:

        analysis.to_csv(
            csv_output,
            index=False,
            encoding="utf-8-sig",
        )

    # Rank all eligible opportunities using the selected CTR estimates.
    eligible, selected = select_opportunities(
        analysis,
        target,
    )

    summary = build_summary(
        analysis,
        eligible,
        selected,
        target,
        days,
    )

    # Report the final distribution of selected estimation methods.
    print("\nSelected estimation methods:")

    for method in (
        "Statistical",
        "Historical",
        "Machine Learning",
    ):

        method_rows = selected.loc[
            selected["estimation_method"].eq(method)
        ]

        print(
            f"  {method}: "
            f"{len(method_rows):,} pages, "
            f"{method_rows['potential_clicks'].sum():,.2f} "
            "potential extra clicks"
        )

    print(
        f"\nTotal potential extra clicks: "
        f"{summary['selected_potential_clicks']:,.2f}"
    )

    output = (
        PROJECT_ROOT
        / "reports"
        / "seo_opportunities"
        / "ctr_opportunities.xlsx"
    )

    device_data = load_device_csv(
        device_csv_paths
    )

    device_reports = {}
    device_summary = {}

    if device_data is not None:

        evaluation_start = pd.Timestamp(
            summary["evaluation_start"]
        )

        evaluation_end = pd.Timestamp(
            summary["evaluation_end"]
        )

        main_eval = remove_fragment_urls(
            pages
        )

        main_eval = main_eval.loc[
            main_eval["date"].between(
                evaluation_start,
                evaluation_end,
            )
        ]

        main_imp = float(
            main_eval["impressions"].sum()
        )

        main_clicks = float(
            main_eval["clicks"].sum()
        )

        for device in ("mobile", "desktop"):

            subset = device_data.loc[
                device_data["device_category"].eq(device)
            ].copy()

            evaluation = subset.loc[
                subset["date"].between(
                    evaluation_start,
                    evaluation_end,
                )
            ]

            evaluation = remove_fragment_urls(
                evaluation
            )

            device_summary[device] = {
                "impressions": int(
                    evaluation["impressions"].sum()
                ),
                "clicks": int(
                    evaluation["clicks"].sum()
                ),
                "impression_coverage": (
                    float(evaluation["impressions"].sum())
                    / main_imp
                    if main_imp
                    else None
                ),
                "click_coverage": (
                    float(evaluation["clicks"].sum())
                    / main_clicks
                    if main_clicks
                    else None
                ),
                "eligible": 0,
            }

            if (
                subset.empty
                or subset["date"].min() >= evaluation_start
            ):
                continue

            # Device reports remain independent statistical analyses.
            device_analysis = analyze_ctr_opportunities(
                subset,
                days,
                page_type_patterns=patterns,
                minimum_effective_peers=minimum_effective_peers,
                minimum_historical_impressions=minimum_historical_impressions,
                url_policy=policy,
            )

            # Reject device reports with different evaluation end dates.
            if (
                not device_analysis.empty
                and device_analysis["evaluation_end"].iloc[0]
                != str(evaluation_end.date())
            ):
                continue

            # Require multiple independent historical peers.
            device_analysis = device_analysis.loc[
                device_analysis["benchmark_effective_pages"] >= 3
            ].copy()

            _, device_selected = select_opportunities(
                device_analysis,
                target,
            )

            device_reports[device] = device_selected

            device_summary[device]["eligible"] = int(
                len(device_selected)
            )

    if user_settings.export_ctr_excel:

        write_ctr_workbook(
            analysis,
            selected,
            summary,
            output,
            language,
            device_reports=device_reports,
            device_summary=device_summary,
        )

        print(f"CTR report saved to: {output}")

    if user_settings.export_ctr_csv:

        print(
            f"CTR diagnostic CSV saved to: {csv_output}"
        )

    print(
        f"Analyzed pages: "
        f"{summary['analyzed_pages']:,}"
    )

    print(
        f"Eligible opportunities: "
        f"{summary['eligible_pages']:,}"
    )

    print(
        f"Selected opportunities: "
        f"{summary['selected_pages']:,}"
    )

    print(
        "All eligible opportunities included; "
        "no automatic coverage cutoff."
    )


if __name__ == "__main__":
    main()
