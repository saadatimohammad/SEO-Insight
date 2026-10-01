# Teammate Learning Guide: Understanding SEO Intelligence

## 1\. The problem we are solving

A website can appear in Google Search thousands of times without receiving many visits. The project converts search-performance exports into structured, validated datasets and reports that help a marketer ask better questions:

* Which pages receive impressions but comparatively few clicks?
* Is a page's click-through rate unusually low given its search position or similar pages?
* How does current performance compare with historical windows?
* Which observations are supported by enough data to investigate?

The reports support prioritization and interpretation. They do **not** prove that editing a title or meta description will produce a particular number of additional clicks.

## 2\. Core SEO vocabulary

**SEO (Search Engine Optimization):** Improving how a website is discovered and presented in organic search.

**Search query / keyword:** The words a person enters into Google. One query can lead to many pages, and a page can appear for many queries.

**Landing page / URL:** The page shown or visited from a search result.

**Impression:** A count of an eligible appearance of a search result under Google's reporting rules. It is not the same as a user visiting the site.

**Click:** A click from a Google Search result to the property, as counted by Search Console.

**CTR (click-through rate):** `clicks / impressions`. If a page has 50 clicks and 1,000 impressions, its CTR is 5%.

**Average position:** Search Console's impression-weighted average of the reported topmost position for the property/result as applicable. A lower numerical position generally means appearing higher. This is an average, not a fixed ranking.

**Organic traffic:** Visits originating from unpaid search results. Search Console clicks and analytics sessions are related but not interchangeable.

**Search intent:** The underlying purpose of a query, such as learning, navigating to a brand, or purchasing. Anonymous keyword IDs do not retain intent information.

**Branded query:** A query containing a brand name. Brand analysis generally requires original text or carefully derived non-sensitive attributes.

**Device:** Desktop, mobile, or tablet, depending on export dimensions.

**Country:** Geographic reporting dimension; not necessarily a user's permanent residence.

**Evaluation period:** The recent period being analyzed.

**Historical comparison window:** An earlier, separate time interval used for context.

**Peer benchmark:** A comparison based on other pages, potentially constrained by page type or ranking. It is an estimate, not a universal expected CTR.

**Percentage point (pp):** Absolute difference between two percentages. A CTR rise from 3% to 5% is +2 pp, not +2% relative. Relative growth is approximately 66.7%.

## 3\. Google Search Console and Looker Studio

**Google Search Console (GSC)** is the source of Google Search performance measurements. A verified site/property can inspect performance by supported dimensions such as queries, pages, dates, countries, and devices. Some data may be anonymized or omitted by Google, and exports can be affected by aggregation and connector limits.

**Looker Studio** is Google's reporting and visualization platform. It can connect to Search Console, display tables/charts, and export data used by this project. Looker Studio is not a second independent measurement system here: it presents data obtained through the Search Console connector.

The workflow is:

1. Search Console collects search-performance metrics.
2. Looker Studio accesses those metrics through its connector.
3. Exports provide the tabular files used by the Python project.
4. The separate anonymizer creates public-safe working copies.
5. SEO Intelligence cleans and analyzes those copies.

**Important:** Exported site, page, and query datasets can have different levels of aggregation. Totals need not match exactly. Never assume a row in a query export is equivalent to a row in a page export.

## 4\. A small example

Suppose two pages have these recent results:

|Page|Impressions|Clicks|CTR|Average position|
|-|-:|-:|-:|-:|
|`/item/000001`|10,000|200|2.0%|4.2|
|`/blog/000002`|1,000|70|7.0%|2.8|

Page A has more clicks but lower CTR. That does **not** automatically make it a problem. CTR depends on ranking, query mix, brand recognition, search-result features, device, and intent. A fair comparison needs context and enough evidence.

A benchmark of 3.5% versus an observed 2.0% represents a gap of **1.5 percentage points**. It does not guarantee a 1.5-point increase after optimization.

## 5\. From raw data to cleaned data

The project's `data/raw/data\_studio/` directory has three subdirectories:

* `site/`: site-level export(s).
* `pages/`: landing-page export(s).
* `queries/`: search-query export(s).

The preparation pipeline discovers files, reads them in manageable chunks, standardizes columns, validates dates and numbers, handles missing values, identifies duplicate keys, and separates rejected records where applicable.

Cleaned data is written to:

```text
data/processed/site\_clean.csv
data/processed/pages\_clean.csv
data/processed/queries\_clean.csv
```

A cleaned file is not the same as a report. It is an internal intermediate dataset reused by subsequent steps.

## 6\. Why the three cleaned files can have different dates

The latest shared `main.py` reads `User\_Inputs.xlsx` and only proceeds when at least one CTR report is selected. Its normal preparation scope is:

```python
required\_datasets = ("pages",)
SAVE\_OUTPUT = True
OVERWRITE = True
```

This means that **pages** is refreshed on a normal run; **site** and **queries** remain unchanged. The `overwrite` flag controls whether an existing selected output may be replaced; it does not select additional datasets.

To rebuild all three datasets after replacing source exports with anonymized data, temporarily use:

```python
required\_datasets = ("site", "pages", "queries")
```

Run the program with a report selected, verify all three outputs, and restore pages-only mode if appropriate.

## 7\. What the two CTR reports mean

### CTR Opportunities

The opportunities workflow compares observed page performance with contextual/historical peer expectations, uses page-type patterns and eligibility rules, and provides a shortlist for review. A page may be excluded when evidence is insufficient. URL quality checks and canonical diagnostics help flag suspicious URL variants; normalization diagnostics should not be mistaken for automatic row merging.

The inspected snapshot included a summary, opportunity tables, optional device views when explicit device files are supplied, and a methodology/glossary sheet. In the user-shared latest entry point, the opportunities runner is called with an empty device-file list; do not expect separate device reports to contain independent evidence unless device inputs are actually provided.

### CTR Performance

The performance workflow summarizes eligible pages and compares evaluation-period CTR with historical windows and peer metrics. It includes pages that perform both above and below benchmarks, rather than only opportunities. A historical/peer estimate is observational. Reported rate differences labeled `pp` are percentage points.

**The two reports answer different questions:** opportunities asks *what deserves investigation?*; performance asks *how are the pages performing relative to useful references?*

## 8\. Why anonymization matters

Original page URLs and queries can reveal the website, products, brand names, and commercially sensitive strategy. A separate anonymizer substitutes stable identifiers such as:

```text
https://seo-insight.test/item/000001
keyword\_000001
```

Stable IDs are essential: the same original query should receive the same pseudonym in every row and file. The private URL and keyword mapping tables must stay outside the public repository.

**Caution:** Anonymization is not just replacing two columns. Inspect exported workbooks, notebook outputs, comments, file names, screenshots, and Git history for remaining identifiers.

A query like `keyword\_000001` still supports counting clicks and impressions, but it cannot be classified reliably as branded, transactional, or informational from its text alone.

## 9\. Excel versus CSV: a common trap

Excel worksheets have a hard limit of 1,048,576 rows, including headers. A CSV can contain millions of rows. When Excel warns that the dataset is too large, it means Excel cannot show every row in its grid. **It does not mean the CSV lost its extra records.**

Do not save an oversized processed CSV from Excel. Inspect it with Python, a database, or a tool built for large datasets.

A safe, memory-light record count in Python:

```python
import csv
from pathlib import Path

path = Path("data/processed/queries\_clean.csv")
with path.open("r", encoding="utf-8-sig", newline="") as f:
    reader = csv.reader(f)
    next(reader, None)  # header
    print("Data rows:", sum(1 for \_ in reader))
```

Check sample query pseudonyms without loading the entire file:

```python
import pandas as pd

sample = pd.read\_csv(
    "data/processed/queries\_clean.csv",
    nrows=10,
    encoding="utf-8-sig",
)
print(sample.columns.tolist())
print(sample\["query"].tolist())
```

The exact canonical column names depend on the project's schema normalization.

## 10\. How to run the project together

1. Pull the latest Git changes and create a feature branch for your work.
2. Use a separate Python virtual environment for each developer.
3. Keep original and private data outside Git. Share only approved anonymized test data.
4. Confirm `config/config.toml` URL patterns match anonymized paths such as `/item/`, `/collection/`, and `/blog/` **if those are actually used**.
5. Set report selections in `User\_Inputs.xlsx`.
6. Run `python main.py` from the repository root.
7. Inspect the validation report and selected CTR reports.
8. Run `python -m pytest tests` before proposing a merge.
9. Commit code and documentation, not private mappings, credentials, or oversized local outputs.

Avoid having two developers edit the same large binary workbook simultaneously. Git can merge text files far more reliably than `.xlsx` files.

## 11\. Troubleshooting

|Symptom|Likely explanation|Next check|
|-|-|-|
|`queries\_clean.csv` remains old|Normal entry point prepares only `pages`|Check `required\_datasets`|
|Old real keywords appear|Source exports or processed query file were not refreshed|Inspect raw input and rebuild `queries`|
|Strange Persian characters in Excel|CSV encoding interpreted incorrectly|Read with Python using UTF-8 / UTF-8-SIG|
|Excel says file is too large|Worksheet row limit|Do not save it in Excel|
|URLs classified as unknown|URL path patterns do not match anonymized routes|Check TOML page-type patterns|
|MySQL `1045`|Authentication rejected|Check user/password source; do not paste secrets|
|No reports run|No report selected|Check `User\_Inputs.xlsx`|
|File exists error|Save requested without overwrite permission|Check `overwrite` argument|

## 12\. Discussion questions for teammates

* Why might a page with high impressions and low CTR still be performing reasonably?
* Why should query totals and page totals not be blindly added together?
* What is lost when real query text becomes an anonymous identifier?
* Why is `OVERWRITE=True` insufficient to refresh `queries\_clean.csv` when only `pages` is selected?
* What does a +2 pp CTR gap mean?
* Why can Python analyze a 2-million-row CSV even when Excel cannot display it fully?

## 13\. Scope and verification

This guide combines the user-confirmed 16 October entry-point behavior with modules from the available 14 October code snapshot. It explains the observed architecture and intended usage; it does not claim that all current live source files, settings, or tests have been revalidated after the latest edits.