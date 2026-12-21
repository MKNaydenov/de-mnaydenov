# Data platform cost estimate

A one-page site with a discovery questionnaire and two cost estimators.
Visitors choose a scope (Data Platform, BI & Analytics, AI & GenAI) and a level
of detail, answer the questions and email them to us. They can also see an
estimated monthly cost for Databricks, Snowflake and Microsoft Fabric, and
compare data ingestion tools (Azure Data Factory, Fivetran, Airbyte and
Snowflake Openflow), based on **official vendor list prices**. Microsoft's
prices update automatically; the others are entered by hand.

## Files

| File | What it is |
|---|---|
| `index.html` | The page. Change only the `SETTINGS` block at the top (company name, email). |
| `discovery-questions.md` | The questions of the Discovery questionnaire. The page is built from this file: to add, remove or reword a question, edit it and ask Claude Code to sync the page. |
| `prices.json` | The prices. Updated automatically. Don't edit it by hand, except for Snowflake, Fivetran, Airbyte and Openflow (see below). |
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
- **Azure Data Factory:** orchestration per 1,000 activity runs and data
  movement, for the Azure integration runtime (per DIU-hour) and the
  self-hosted integration runtime (per hour of copy time), East US.

These come from Microsoft's public Azure Retail Prices API. If a price changed,
the workflow updates `prices.json` and saves it, and GitHub Pages republishes
the page. Nobody has to do anything.

Values that look wrong are never saved. A value counts as wrong if it is far
outside a normal range, or if the price couldn't be found. The run summary
lists any such values.

**Snowflake (by hand, about twice a year):** Snowflake publishes no price API.
In January and July the workflow opens a GitHub issue as a reminder, which also
covers Fivetran, Airbyte and Snowflake Openflow. When it does:

1. Compare the prices at https://www.snowflake.com/pricing/ (AWS US East).
2. Edit `prices.json` on GitHub with the pencil icon.
3. Change `snowStd`, `snowEnt`, `snowBc` or `snowSto` if needed, and set
   `updated` to today's date.
4. Commit, then close the issue.

**Fivetran, Airbyte and Snowflake Openflow (by hand, with the same reminder):**
these are in the `ingestion` section of `prices.json`. Use only official list
prices from these sources, then set `ingestionUpdated` to today's date:

| Price | Keys | Source |
|---|---|---|
| Fivetran MAR tiers per connection (Standard, Enterprise, Business Critical) | `fivetranTiers`, `fivetranPlan` | Fivetran Service Consumption Table v11, 1 Nov 2026 (verify): https://www.fivetran.com/legal/service-consumption-table |
| Airbyte plan, included credits and credit price | `airbyteBase`, `airbyteIncludedCredits`, `airbyteCreditPrice` | https://airbyte.com/pricing |
| Airbyte credits per million API rows and per GB | `airbyteCreditsPerMRowsApi`, `airbyteCreditsPerGbDb`, `airbyteCreditsPerGbFiles` | https://docs.airbyte.com/platform/cloud/managing-airbyte-cloud/manage-credits |
| Snowflake Openflow credits per vCPU-hour (BYOC deployment) | `openflowCreditsPerVcpuHour` | Snowflake Service Consumption Table, Table 1(h) "Table for Snowflake Openflow": https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf, and https://docs.snowflake.com/en/user-guide/data-integration/openflow/cost |
| AWS EC2 on-demand prices for Openflow BYOC infrastructure (Linux, us-east-1) | `awsEc2Hour`, `awsEc2Source`, `awsEc2Date` | https://aws.amazon.com/ec2/pricing/on-demand/ |
| EC2 instance types Openflow BYOC uses (management node and runtime sizes) | `openflowByocInstances` | https://docs.snowflake.com/en/user-guide/data-integration/openflow/cost-byoc |
| Azure VM for a self-hosted integration runtime (D4s v5 Windows, East US) | `adfShirVmHour`, `adfShirVmSource` | Azure Retail Prices API, https://azure.microsoft.com/pricing/details/virtual-machines/windows/ |

`openflowCreditsPerVcpuHour` is the BYOC price, 0.0225 credits per vCPU-hour
(table effective 18 December 2026). A Snowflake-hosted (SPCS) Openflow runtime
is billed per instance instead (Table 1(f)) and isn't estimated on the page. If
the value is set to `null`, the page shows "Rate needed" for Openflow.

If you change these prices, also change `FALLBACK_INGESTION` near the top of
`index.html`, which the page uses when `prices.json` can't be loaded.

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
