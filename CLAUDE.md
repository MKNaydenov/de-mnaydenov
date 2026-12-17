# Project: data platform cost estimate

A one-page questionnaire. Visitors answer questions about their data workload
and see an estimated monthly cost for Databricks, Snowflake and Microsoft
Fabric. They can then email their answers to us. It's hosted on GitHub Pages
from this public repository.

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
  frameworks. External resources: Google Fonts only.
- **Insert user-entered values as text**, never as HTML.
- **After changing `index.html`, check the page in Live Preview** (right-click
  `index.html` → Show Preview).
- **Commit messages:** short and in plain English, e.g. "Add question about BI
  users".

## Publishing

Push to `main`. GitHub Pages republishes within a minute or two.
