import argparse
from pathlib import Path
import pandas as pd

from config.settings import DATASETS, PROJECT_ROOT, load_config
from src.analysis.seo_opportunities.ctr.core import (
    analyze_ctr_opportunities, validate_evaluation_days, remove_fragment_urls,
)
from src.analysis.seo_opportunities.ctr.prioritization import (
    build_summary, select_opportunities,
)
from src.analysis.seo_opportunities.ctr.reporting import write_ctr_workbook
from src.data.schemas import col
from src.analysis.seo_opportunities.ctr.url_quality import URLPolicy, filter_urls


def load_device_csv(paths):
    """Accept raw GSC device exports or canonical device-date CSVs.

    Never infer missing device impressions from undimensioned pages.
    """
    frames = []
    aliases = {"Landing Page": "landing_page", "Date": "date",
               "Device Category": "device_category", "Impressions": "impressions",
               "Url Clicks": "clicks", "URL CTR": "CTR", "Average Position": "avg_position"}
    for path in paths:
        frame = pd.read_csv(path, encoding="utf-8-sig")
        frame = frame.rename(columns=aliases)
        required = {"landing_page", "date", "device_category", "impressions", "clicks", "avg_position"}
        if not required.issubset(frame.columns):
            raise ValueError(f"Device file missing columns: {required - set(frame.columns)}")
        frame["date"] = pd.to_datetime(frame["date"], format="mixed", errors="raise")
        frame["device_category"] = frame["device_category"].astype(str).str.lower()
        frame["CTR"] = frame["clicks"] / frame["impressions"].replace(0, float("nan"))
        frames.append(frame)
    if not frames:
        return None
    result = pd.concat(frames, ignore_index=True)
    # Fail rather than silently double-count duplicated export rows.
    if result.duplicated(["landing_page", "date", "device_category"]).any():
        raise ValueError("Duplicate URL/date/device keys across device files")
    return result


# Analyze prepared pages and optionally supplied device exports.
def main(device_csv_paths=None, user_settings=None):
    if device_csv_paths is None:
        parser = argparse.ArgumentParser(description="Generate CTR opportunity workbook")
        parser.add_argument("--device-csv", nargs="*", default=[],
                            help="One or more GSC device-by-page-by-date CSV exports")
        device_csv_paths = parser.parse_args().device_csv
    settings = load_config().get("ctr_opportunities", {})
    if user_settings is None:
        from src.user_inputs import load_user_settings
        user_settings = load_user_settings(PROJECT_ROOT / "User_Inputs.xlsx")
    days = validate_evaluation_days(user_settings.analysis_period_days)
    target = None  # User chooses their own cutoff using cumulative coverage.
    language = settings.get("report_language", "en")
    source = DATASETS["pages"]["cleaned_path"]
    if not source.is_file():
        raise FileNotFoundError(f"Prepared pages dataset not found: {source}")
    pages = pd.read_csv(source, parse_dates=[col("date")], encoding="utf-8")
    patterns = settings.get("page_type_patterns")
    url_settings = settings.get("url_quality", {})
    policy = URLPolicy(**{key: value for key, value in url_settings.items()
                          if key in URLPolicy.__dataclass_fields__})
    _, url_audit = filter_urls(pages, col("landing_page"), policy)
    print(f"URL quality: {url_audit['retained_rows']:,} / {url_audit['input_rows']:,} rows retained")
    print(f"URL exclusions: {url_audit['excluded_by_reason']}")
    if url_audit['canonical_key_collisions']:
        print(f"WARNING: {url_audit['canonical_key_collisions']} URL canonical-key collisions detected; "
              "variants have NOT been merged.")
    analysis = analyze_ctr_opportunities(pages, days, page_type_patterns=patterns,
        minimum_effective_peers=float(settings.get("minimum_effective_peers", 3)),
        minimum_historical_impressions=int(settings.get("minimum_historical_impressions", 10)),
        url_policy=policy)
    # Diagnostic export: all analyzed pages, including non-eligible statuses.
    # Reuse the exact analysis dataframe that feeds the management workbook.
    csv_output = PROJECT_ROOT / "reports" / "seo_opportunities" / "ctr_opportunities.csv"
    csv_output.parent.mkdir(parents=True, exist_ok=True)
    if user_settings.export_ctr_csv:
        analysis.to_csv(csv_output, index=False, encoding="utf-8-sig")
    eligible, selected = select_opportunities(analysis, target)
    summary = build_summary(analysis, eligible, selected, target, days)
    output = PROJECT_ROOT / "reports" / "seo_opportunities" / "ctr_opportunities.xlsx"
    device_data = load_device_csv(device_csv_paths)
    device_reports, device_summary = {}, {}
    if device_data is not None:
        evaluation_start = pd.Timestamp(summary["evaluation_start"])
        evaluation_end = pd.Timestamp(summary["evaluation_end"])
        main_eval = remove_fragment_urls(pages)
        main_eval = main_eval.loc[main_eval["date"].between(evaluation_start, evaluation_end)]
        main_imp = float(main_eval["impressions"].sum())
        main_clicks = float(main_eval["clicks"].sum())
        for device in ("mobile", "desktop"):
            subset = device_data.loc[device_data["device_category"].eq(device)].copy()
            evaluation = subset.loc[subset["date"].between(evaluation_start, evaluation_end)]
            evaluation = remove_fragment_urls(evaluation)
            device_summary[device] = {
                "impressions": int(evaluation["impressions"].sum()),
                "clicks": int(evaluation["clicks"].sum()),
                "impression_coverage": float(evaluation["impressions"].sum()) / main_imp if main_imp else None,
                "click_coverage": float(evaluation["clicks"].sum()) / main_clicks if main_clicks else None,
                "eligible": 0,
            }
            if subset.empty or subset["date"].min() >= evaluation_start:
                continue
            # Device evaluation must match the undimensioned reporting window.
            # We append zero-click / zero-impression anchor rows only to establish end date
            # if the device export ends earlier, never to fabricate a page observation.
            device_analysis = analyze_ctr_opportunities(subset, days, page_type_patterns=patterns,
                minimum_effective_peers=float(settings.get("minimum_effective_peers", 3)),
                minimum_historical_impressions=int(settings.get("minimum_historical_impressions", 10)),
                url_policy=policy)
            if not device_analysis.empty and device_analysis["evaluation_end"].iloc[0] != str(evaluation_end.date()):
                # Different device end dates would make opportunities incomparable.
                continue
            # Device-specific evidence requires multiple independent historical peers.
            device_analysis = device_analysis.loc[device_analysis["benchmark_effective_pages"] >= 3].copy()
            _, device_selected = select_opportunities(device_analysis, target)
            device_reports[device] = device_selected
            device_summary[device]["eligible"] = int(len(device_selected))
    if user_settings.export_ctr_excel:
        write_ctr_workbook(analysis, selected, summary, output, language,
                           device_reports=device_reports, device_summary=device_summary)
    if user_settings.export_ctr_excel:
        print(f"CTR report saved to: {output}")
    if user_settings.export_ctr_csv:
        print(f"CTR diagnostic CSV saved to: {csv_output}")
    print(f"Analyzed pages: {summary['analyzed_pages']:,}")
    print(f"Eligible opportunities: {summary['eligible_pages']:,}")
    print(f"Selected opportunities: {summary['selected_pages']:,}")
    print("All eligible opportunities included; no automatic coverage cutoff.")


if __name__ == "__main__":
    main()
