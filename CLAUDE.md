# Project: data platform cost estimate

A one-page site that prepares visitors for our first meeting. They choose a
technical or a business questionnaire, answer it, and email their answers to
us. The technical one also shows an estimated monthly cost for Databricks,
Snowflake and Microsoft Fabric. It's hosted on GitHub Pages from this public
repository.

## Views

`index.html` holds three views, switched with the URL hash. Each has a heading
block in `<header>` and a content block in `<main>`, marked `data-view`; the
`route()` function at the end of the script shows one and hides the others.

- **Landing** (no hash): two cards linking to the questionnaires.
- **Technical** (`#technical`): workload questions, cost cards, "About your
  project" and a send box. Email subject: "Cost estimate: [company]".
- **Business** (`#business`): plain-language questions, no cost cards. Its
  fields and send box use ids starting with `b_`, and its summary
  (`businessSummary()` / `businessHtml()`) contains only business answers.
  Email subject: "Business questionnaire: [company]".

Each view has its own form, so answers are kept when switching. Both send boxes
use the shared `sendBox()` function.

## Export

Each send box has an **Export** button (added by `exportPanel()`) that opens an
inline panel: which sections to include, and the format.

- Sections are listed per view in `EXPORTS`; all three formats are built from
  the same list. Notes are their own section.
- **Excel (.xlsx):** built with ExcelJS, loaded only on the first Excel
  download. A "Summary" sheet, then one sheet per section (Question | Answer;
  "Prices used" has Price | Value | Region | Source).
- **PDF:** the chosen sections as the Copy summary tables, put in `#printout`
  and printed on their own (`body.exporting` print CSS).
- **CSV:** Section, Question, Answer, UTF-8 with BOM. Answers that start like a
  formula get a leading apostrophe.
- File name: "[Company] - Cost estimate - YYYY-MM-DD" or "[Company] - Business
  questionnaire - YYYY-MM-DD", "Draft" without a company.

## Files

- `index.html`: the whole page (HTML, CSS and JavaScript in one file).
  - The `SETTINGS` block at the top holds only the company name and the sales
    email.
  - Prices are loaded from `prices.json`. `FALLBACK_PRICES` in `index.html` is
    used only when that file can't be loaded, e.g. when the page is opened by
    double-click.
- `prices.json`: current vendor list prices (USD).
  - Keys: `dbxDbu`, `dbxSto`, `snowStd`, `snowEnt`, `snowBc`, `snowSto`,
    `fabCu`, `fabRes`, `fabSto`.
  - `updated`: the date of the last change, `YYYY-MM-DD`.
- `scripts/update_prices.py`: reads Microsoft's public Azure Retail Prices
  API.
  - Covers Fabric CU-hour, the Fabric reservation discount, OneLake, Databricks
    Premium Serverless SQL DBU and ADLS Gen2 hot storage.
  - Values outside a sanity range are never applied.
  - Uses only the Python standard library.
- `.github/workflows/update-prices.yml`: runs the script on the 1st of every
  month, or manually from Actions.
  - Commits `prices.json` directly when prices change; GitHub Pages then
    republishes.
  - In January and July it opens an issue reminding us to check Snowflake.

## Rules

- **Only official vendor list prices.** Never add custom or negotiated discounts.
  - "1-year commitment" applies only Microsoft's published Fabric reservation
    discount.
  - Databricks and Snowflake show list price, with a note that discounts are
    negotiated.
- **Snowflake has no price API.** Its prices are updated by hand in
  `prices.json`.
- **Keep the cost calculation unchanged** unless explicitly asked.
  - Size mapping: Small, Medium, Large and X-Large map to:
    - Databricks: 12 / 24 / 40 / 80 DBU/hr
    - Snowflake: 2 / 4 / 8 / 16 credits/hr
    - Fabric: F16 / F32 / F64 / F128
  - Fabric pay-as-you-go is billed for active hours only. A Fabric reservation
    is billed for 730 hours/month.
- **Keep the page as one self-contained `index.html`.** No build step, no
  frameworks. External resources: Google Fonts, plus ExcelJS 4.4.0 from
  cdnjs, loaded only when someone downloads an Excel export and checked with
  its published integrity hash (`EXCELJS` in the script). Change the URL and
  the hash together.
- **Insert user-entered values as text**, never as HTML.
- **After changing `index.html`, check the page in Live Preview** (right-click
  `index.html` → Show Preview).
- **Commit messages:** short and in plain English, e.g. "Add question about BI
  users".

## Publishing

Push to `main`. GitHub Pages republishes within a minute or two.
