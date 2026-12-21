# Project: data platform cost estimate

A one-page site that prepares visitors for our first meeting. They choose a
technical or a business questionnaire, answer it, and email their answers to
us. The technical one also shows an estimated monthly cost for Databricks,
Snowflake and Microsoft Fabric. A third view, the running cost estimator, gives
a detailed monthly running cost. It's hosted on GitHub Pages from this public
repository.

## Views

`index.html` holds four views, switched with the URL hash. Each has a heading
block in `<header>` and a content block in `<main>`, marked `data-view`; the
`route()` function at the end of the script shows one and hides the others.

- **Landing** (no hash): three cards linking to the other views.
- **Technical** (`#technical`): workload questions, cost cards, "About your
  project" and a send box. Email subject: "Cost estimate: [company]".
- **Business** (`#business`): plain-language questions, no cost cards. Its
  fields and send box use ids starting with `b_`, and its summary
  (`businessSummary()` / `businessHtml()`) contains only business answers.
  Email subject: "Business questionnaire: [company]".
- **Running cost estimator** (`#estimator`): detailed inputs (form `#ef`, ids
  starting with `e_`), three cost cards with a breakdown, and an export box with
  no email. See "Running cost estimator" below.

Each view has its own form, so answers are kept when switching. Both send boxes
use the shared `sendBox()` function.

## Running cost estimator

`estCalc(inputs)` computes one scenario, `estAll()` computes low, expected and
high, and `renderEst()` draws the cards. Prices come only from `prices.json`;
every other number is an input or an assumption, and the page and exports say
so. It doesn't change the technical view's `calc()`.

- **Profiles** (`PROFILES`, fields in `PF`): Small, Medium (default) and
  Enterprise, each with a low and a high value for initial raw data, new raw
  data per month, Bronze history, refresh frequency, ETL size, developers, BI
  users, environments and Time Travel days. The low/high values are editable
  in Advanced assumptions (for this visit only).
- **Choosing a profile** fills those inputs with the expected value: the middle
  of the range, rounded to the input's step; with two options, the first. Other
  inputs are left as they are. Changing any input in the cards shows "Custom"
  on the profile; clicking the profile again resets its inputs.
- **Range:** Expected = the form's inputs. Low and High = the same inputs with
  every profile field at its low or high value. Cards show Expected per month
  and per year, the range, and a range bar (one scale for all three cards). The
  "lowest estimated cost" badge uses Expected.

- **Storage (TB, after compression):** Bronze = (initial raw + new raw per
  month × months kept) ÷ compression. Silver and Gold = initial raw ÷
  compression × their % of Bronze. Data = sum of the ticked layers.
- **Time travel:** layer size × daily change rate × retention days.
  Snowflake: Standard allows at most 1 day, Enterprise and above 90 (the input
  is clamped and a note shown). Fail-safe = 7 days × daily changes for
  permanent tables. "Transient tables for Bronze" removes Bronze's Fail-safe
  and limits its Time Travel to 1 day (Snowflake only).
- **Hours per month:** ETL = runs per day (1 / 6 / 24 / 96) × run minutes ÷
  60, capped at 24, × active days; streaming = 730. BI = BI hours × days.
  Developers = developer hours × days.
- **Clusters:** BI = ceil(BI users × peak % ÷ users per cluster), at least 1
  (0 with no users), Medium size. Developers = ceil(developers ÷ developers per
  cluster), at the developer cluster size.
- **Compute:** hours × size rate × clusters × price. Databricks DBU/hr ×
  `dbxDbu`; Snowflake credits/hr × the edition price; same size mapping as the
  technical view.
- **Fabric:** CU-hours (hours × CU × clusters) ÷ active hours (the longest of
  ETL, BI and developer hours per day × days; 730 for streaming) gives the
  average CU. The smallest F SKU from F2 to F2048 that covers it is billed for
  the active hours, or 730 hours with streaming or a reservation (with the
  `fabRes` discount). The cost is split over ETL, BI and developers by
  CU-hours.
- **Environments:** compute and storage are worked out for PROD. DEV and QA add
  their % of PROD compute and of PROD storage (defaults 25/25 and 10/20).
- **Storage cost:** (data + time travel + Fail-safe) × `dbxSto`, `snowSto` or
  `fabSto`, per environment.
- **Export sections:** Inputs (with the profile), Profile ranges (Low |
  Expected | High), Assumptions, Results per platform (Expected), Cost range
  (low, expected and high per month and per year) and Breakdown (every item for
  Low, Expected and High, one column per platform).


## Export

Each send box, and the estimator's export box, has an **Export** button (added
by `exportPanel()`) that opens an inline panel: which sections to include, and the format.

- Sections are listed per view in `EXPORTS`; all three formats are built from
  the same list. Notes are their own section.
- **Excel (.xlsx):** built with ExcelJS, loaded only on the first Excel
  download. A "Summary" sheet, then one sheet per section (Question | Answer;
  "Prices used" has Price | Value | Region | Source).
- **PDF:** the chosen sections as the Copy summary tables, put in `#printout`
  and printed on their own (`body.exporting` print CSS).
- **CSV:** Section, Question, Answer, UTF-8 with BOM. Answers that start like a
  formula get a leading apostrophe.
- File name: "[Company] - Cost estimate - YYYY-MM-DD", "[Company] - Business
  questionnaire - YYYY-MM-DD" or "[Company] - Running cost estimate -
  YYYY-MM-DD", "Draft" without a company.

## Files

- `index.html`: the whole page (HTML, CSS and JavaScript in one file).
  - The `SETTINGS` block at the top holds only the company name and the sales
    email.
  - Prices are loaded from `prices.json`. `FALLBACK_PRICES` in `index.html` is
    used only when that file can't be loaded, e.g. when the page is opened by
    double-click. The update script keeps it equal to `prices.json`; don't
    edit it by hand.
- `prices.json`: current vendor list prices (USD).
  - Keys: `dbxDbu`, `dbxSto`, `snowStd`, `snowEnt`, `snowBc`, `snowSto`,
    `fabCu`, `fabRes`, `fabSto`.
  - `updated`: the date of the last change, `YYYY-MM-DD`.
- `scripts/update_prices.py`: reads Microsoft's public Azure Retail Prices
  API.
  - Covers Fabric CU-hour, the Fabric reservation discount, OneLake, Databricks
    Premium Serverless SQL DBU and ADLS Gen2 hot storage.
  - Values outside a sanity range are never applied.
  - Then copies all prices and `updated` from `prices.json` into the
    `FALLBACK_PRICES` line of `index.html` (every run, so hand edits to
    Snowflake prices are copied too).
  - Uses only the Python standard library.
- `.github/workflows/update-prices.yml`: runs the script on the 1st of every
  month, or manually from Actions.
  - Commits `prices.json` and `index.html` directly when either changes;
    GitHub Pages then republishes.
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
