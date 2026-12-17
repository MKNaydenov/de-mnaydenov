# Data platform cost estimate

A one-page questionnaire. Visitors answer a few questions and see an estimated
monthly cost for Databricks, Snowflake and Microsoft Fabric, based on **official
vendor list prices that update automatically**.

## Files

| File | What it is |
|---|---|
| `index.html` | The page. Change only the `SETTINGS` block at the top (company name, email). |
| `prices.json` | The prices. Updated automatically. Don't edit it by hand, except for Snowflake (see below). |
| `scripts/update_prices.py` | Reads current prices from Microsoft's public price list. |
| `.github/workflows/update-prices.yml` | Runs the price check every month and saves new prices. |

## Setup (once)

1. Put all files in the root of the repository, next to this README. Keep the
   hidden `.github` folder. Commit and sync.
2. **Settings → Actions → General → Workflow permissions:** choose **Read and
   write permissions**. Save. This lets the workflow save new prices.
3. **Settings → Pages:** Source **Deploy from a branch**, branch **main**,
   folder **/ (root)**. Save. After a minute you get the public link.
4. **Actions → Update prices → Run workflow:** run it once to check that it
   works. Open the run to see the summary of what it found.

## How prices stay up to date

**Automatically, on the 1st of every month:**

- **Microsoft Fabric:** price per CU-hour, the 1-year reservation discount, and
  OneLake storage.
- **Databricks:** Premium Serverless SQL price per DBU, plus storage.

These come from Microsoft's public Azure Retail Prices API. If a price changed,
the workflow updates `prices.json` and saves it, and GitHub Pages republishes
the page. Nobody has to do anything.

Values that look wrong are never saved. A value counts as wrong if it is far
outside a normal range, or if the price couldn't be found. The run summary
lists any such values.

**Snowflake (by hand, about twice a year):** Snowflake publishes no price API.
In January and July the workflow opens a GitHub issue as a reminder. When it
does:

1. Compare the prices at https://www.snowflake.com/pricing/ (AWS US East).
2. Edit `prices.json` on GitHub with the pencil icon.
3. Change `snowStd`, `snowEnt`, `snowBc` or `snowSto` if needed, and set
   `updated` to today's date.
4. Commit, then close the issue.

**Run a check now:** Actions → Update prices → **Run workflow**.

## Preview locally

Open the folder in VS Code and use **Live Preview** (right-click
`index.html` → Show Preview). Live Preview loads `prices.json`.

If you open `index.html` by double-clicking it, the browser can't read
`prices.json`, so the page shows the built-in fallback prices instead.

## Only official prices

The page shows vendor list prices only. "1-year commitment" applies Microsoft's
published Fabric reservation discount. Databricks and Snowflake commitment
discounts are negotiated, so the page shows their list price with a note.
