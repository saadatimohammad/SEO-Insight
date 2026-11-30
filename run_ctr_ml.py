import pandas as pd

from config.settings import (
    DATASETS,
    PROJECT_ROOT,
    load_config,
)

from src.analysis.seo_opportunities.ctr.core import (
    validate_pages,
    split_periods,
    aggregate_pages,
)

from src.analysis.seo_opportunities.ctr.url_quality import (
    URLPolicy,
    filter_urls,
)

from src.analysis.machine_learning.prediction import (
    predict_weekly_ctr,
    aggregate_page_predictions,
)


# Generate shared ML predictions and export weekly diagnostic results.
def main(user_settings=None):

    if user_settings is None:
        from src.user_inputs import load_user_settings

        user_settings = load_user_settings(
            PROJECT_ROOT / "User_Inputs.xlsx"
        )

    config = load_config().get(
        "ctr_opportunities",
        {},
    )

    source = DATASETS["pages"]["cleaned_path"]

    if not source.is_file():
        raise FileNotFoundError(
            f"Prepared pages dataset not found: {source}"
        )

    pages = pd.read_csv(
        source,
        encoding="utf-8",
    )

    url_settings = config.get(
        "url_quality",
        {},
    )

    policy = URLPolicy(**{
        key: value
        for key, value in url_settings.items()
        if key in URLPolicy.__dataclass_fields__
    })

    clean, _ = filter_urls(
        validate_pages(pages),
        "landing_page",
        policy,
    )

    _, evaluation, start, end = split_periods(
        clean,
        int(user_settings.analysis_period_days),
    )

    weekly_predictions = predict_weekly_ctr(
        df=clean,
        evaluation_start=start,
        evaluation_end=end,
        page_type_patterns=config["page_type_patterns"],
    )

    page_predictions = aggregate_page_predictions(
        weekly_predictions=weekly_predictions,
        evaluation_pages=aggregate_pages(evaluation),
    )

    output = (
        PROJECT_ROOT
        / "reports"
        / "ctr_ml"
        / "ctr_ml_analysis.csv"
    )

    output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    weekly_predictions.to_csv(
        output,
        index=False,
        encoding="utf-8-sig",
    )

    covered_pages = int(
        page_predictions["ml_expected_ctr"]
        .notna()
        .sum()
    )

    total_pages = len(page_predictions)

    total_impressions = (
        page_predictions["evaluation_impressions"].sum()
    )

    covered_impressions = (
        page_predictions["ml_covered_impressions"].sum()
    )

    coverage = (
        covered_impressions / total_impressions
        if total_impressions > 0
        else 0.0
    )

    print(f"ML evaluation period: {start.date()} - {end.date()}")

    print(
        f"ML weekly predictions: "
        f"{len(weekly_predictions):,}"
    )

    print(
        f"ML covered pages: "
        f"{covered_pages:,} of {total_pages:,}"
    )

    print(
        f"ML impression coverage: "
        f"{coverage:.2%}"
    )

    print(f"ML diagnostic CSV saved to: {output}")

    return page_predictions


if __name__ == "__main__":
    main()