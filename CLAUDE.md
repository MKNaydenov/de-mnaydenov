# Project: data platform cost estimate

A one-page site that prepares visitors for our first meeting. In the
Discovery questionnaire they choose a scope and a level of detail, answer the
questions and email their answers to us; with Data Platform at Extended or
Deep Dive it also shows a quick monthly cost estimate for Databricks,
Snowflake and Microsoft Fabric. Two more views are estimators: the running cost
estimator gives a detailed monthly running cost, and the data ingestion cost
estimator compares tools for loading data. It's hosted on GitHub Pages from
this public repository.

## Views

`index.html` holds four views, switched with the URL hash. Each has a heading
block in `<header>` and a content block in `<main>`, marked `data-view`; the
`route()` function at the end of the script shows one and hides the others.

- **Landing** (no hash): two groups of cards, "Discovery" (the Discovery
  questionnaire) and "Cost estimators" (the two estimators).
- **Discovery questionnaire** (`#discovery`): form `#df`, send box ids
  starting with `d_`. See "Discovery questionnaire" below. Old `#technical`
  and `#business` links open its start step.
- **Running cost estimator** (`#estimator`): presets and scenarios, simple
  inputs and Advanced settings (form `#ef`, ids starting with `e_`), three cost
  cards with a breakdown, and an export box with
  no email. See "Running cost estimator" below.
- **Data ingestion cost estimator** (`#ingestion`): presets and scenarios,
  simple inputs and Advanced settings (form `#inf`, ids starting with `i_`),
  four tool cards and an export box with no email. See "Data
  ingestion cost estimator" below.

Each view has its own form, so answers are kept when switching. The send box
uses the shared `sendBox()` function.

## Discovery questionnaire

**`discovery-questions.md` is the source of truth** for the questions: IDs,
scopes, levels, types, options, hints and character limits. To change a
question, edit that file and ask Claude Code to sync the page from it. The
page holds them as one array, `DQ` (`id`, `scope`, `level`, `type`,
`question`, `options`, `hint`, `maxLength`; `fields` for number questions,
`link` for D8 and D18), and renders every card from it.

- A few extras aren't in the file: D4 (`data-k="workload"`) and G10
  (`data-k="cloud"`) keep the option values `bi`/`mixed`/`eng`/`stream`/`dwh`/
  `ai`/`other` and `azure`/`aws`/`gcp`/`any`, because the quick cost estimate's
  fit notes read them; D8 has its own hint; D8 and D18 have links to the
  estimators. Keep these when syncing.
- **Start step:** scope checkboxes (Data Platform `data`, BI & Analytics `bi`,
  AI & GenAI `ai`; at least one), a level (Essential, Extended, Technical Deep
  Dive) and a live question count. "Generate questionnaire" sets the hash,
  e.g. `#discovery?scope=data,bi&level=extended` (levels `essential`,
  `extended`, `deep`), so the link opens the same questionnaire.
- **Questions:** all cards are rendered once and only shown or hidden, so
  answers are kept when the scope or level changes ("Change scope or level"
  goes back to the start step). Levels add up (E, then X, then D). General
  questions are always shown. Sections: General, Data Platform, BI &
  Analytics, AI & GenAI.
- **Layout:** each question is one full-width row (`.dq`, built by
  `dCard()`): the question with an ⓘ hint tooltip (hover, focus or tap),
  level and scope tags on the right, the answer control below. The left
  border turns blue once the question is answered (set in `dProg()`).
- **Types:** `single` (native select, "-- Select an answer --"), `multi` (a
  button styled like a select that opens a list of checkboxes; closed, it
  shows the ticked options or "N selected" when they don't fit, see
  `msText()`; keyboard: arrows, Home/End, Space/Enter, Esc; closes on a
  click outside or when focus leaves), `text` (one line that auto-grows,
  with a counter), `number` (inputs side by side) and `block` (D8). An
  option called "Other" shows a "Please describe" box while it's chosen.
- **D8, quick cost estimate:** the former technical view's 6 workload inputs
  and 3 cost cards, moved unchanged (`calc()`, ids `storage`, `hours`, `days`,
  `size`, `edition`, `buy`, `cards`), shown for Data Platform at Extended and
  Deep Dive, followed by "Learn more" links to official vendor pricing pages.
- **Progress:** "N of M answered"; D8 always counts as answered.
- **Summary and export:** scope and level first, then contact, then each shown
  section with the shown questions as "D10. Question" (unanswered: "—"). The
  cost estimate (and, in exports, the prices used) follows Data Platform when
  D8 is shown. Email subject: "Discovery questionnaire: [company] ([scopes],
  [level])".

## Running cost estimator

`estCalc(inputs)` computes one scenario, `estAll()` computes low, expected and
high, and `renderEst()` draws the cards. Prices come only from `prices.json`;
every other number is an input or an assumption, and the page and exports say
so. It doesn't change the quick cost estimate's `calc()`.

- **Layout:** a top bar, 11 simple inputs, and everything else in a collapsed
  "Advanced settings" section (with the profile ranges). All inputs keep their
  `e_` ids, so `estInputs()` reads them wherever they are; the simple-mode
  parts are drawn by `renderSimple()`, called at the end of `renderEst()`.
- **Top bar:** "Quick-start presets" (the profiles as pill buttons, each with
  an ⓘ tooltip built from `PROFILES`), "Ready scenarios" (`SCEN`), "Detected
  profile" (`detectProfile()`: the profile whose ranges hold most inputs; a tie
  goes to the closest in raw data) and "Complexity score" (`complexity()`, out
  of `CX_MAX` = 21: points for raw data, frequency, compute tier, layers,
  environments, retention, developers, business users and workload focus). The
  score doesn't change the cost.
- **Simple inputs:** raw data volume, medallion architecture, environments,
  retention policy, processing frequency (`e_freq`, with Every 4 hours because
  the Medium profile uses it), active compute per day (= BI hours), developers,
  business users (= BI users), compute tier (= ETL size), primary workload
  focus (`e_work`: only for the complexity score and the export) and purchasing
  model. Snowflake edition is in Advanced settings.
- **Combined dropdowns:** Medallion (`LAYERS`), Environments (`ENVS`) and
  Retention (`RET`: Minimal = 7 days, transient Bronze, 6 months; Standard =
  30 days, 12 months; Compliance = 90 days, 36 months; Standard and Compliance
  keep Fail-safe) only set the checkboxes and numbers in Advanced settings, and
  are read back from them. When nothing matches they show "Custom" ("From
  preset" right after choosing a preset, whose history and Time Travel ranges
  don't match a policy). Medallion options show storage compared with Bronze
  only; Retention options show time travel + Fail-safe as % of the data,
  averaged over the three platforms, and a line under the dropdown describes
  the policy.
- **Profiles** (`PROFILES`, fields in `PF`): Small, Medium (default) and
  Enterprise, each with a low and a high value for initial raw data, new raw
  data per month, Bronze history, refresh frequency, ETL size, developers, BI
  users, environments and Time Travel days. The low/high values are editable
  in Advanced settings (for this visit only).
- **Choosing a preset** fills those inputs with the expected value: the middle
  of the range, rounded to the input's step; with two options, the first. Other
  inputs are left as they are. Changing any input shows "Custom" on the preset;
  clicking it again resets its inputs.
- **Scenarios** (`applyScenario()`): reset every input to the page's default,
  apply the scenario's profile, set the simple inputs, set new raw data per
  month to the same share of raw data as the profile's expected values (10%),
  then apply the scenario's extra values (`x`: E-commerce runs take 10
  minutes). The result equals typing the same values in by hand. Editing any
  input afterwards clears the scenario (the export then says "Custom").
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
  quick cost estimate (D8).
- **Fabric:** CU-hours (hours × CU × clusters) ÷ active hours (the longest of
  ETL, BI and developer hours per day × days; 730 for streaming) gives the
  average CU. The smallest F SKU from F2 to F2048 that covers it is billed for
  the active hours, or 730 hours with streaming or a reservation (with the
  `fabRes` discount). The cost is split over ETL, BI and developers by
  CU-hours.
- **Environments:** compute and storage are worked out for PROD. DEV and TEST add
  their % of PROD compute and of PROD storage (defaults 25/25 and 10/20).
- **Storage cost:** (data + time travel + Fail-safe) × `dbxSto`, `snowSto` or
  `fabSto`, per environment.
- **Export sections:** Inputs (with the profile, the scenario name or
  "Custom", and the workload focus), Profile ranges (Low |
  Expected | High), Assumptions, Results per platform (Expected), Cost range
  (low, expected and high per month and per year) and Breakdown (every item for
  Low, Expected and High, one column per platform).


## Data ingestion cost estimator

Compares Azure Data Factory, Fivetran, Airbyte and Snowflake Openflow.
`ingCalc(inputs)` computes one scenario, `ingAll()` low, expected and high, and
`renderIng()` draws the cards. Breakdown lines show cents below $10.

- **Layout:** like the running cost estimator: a top bar ("Quick-start
  presets" with ⓘ tooltips, "Ready scenarios", "Detected profile" from
  `iDetect()`, "Complexity score" from `iComplexity()`, out of `ICX_MAX` = 16),
  simple inputs, and a collapsed "Advanced settings" section with everything
  else and the profile ranges. The simple-mode parts are drawn by
  `renderISimple()`, called at the end of `renderIng()`.
- **Simple inputs:** "Sources and volume" (databases, SaaS / API apps and file
  sources: a number and a typical size per source, Small / Medium / Large /
  Very large, with examples in each ⓘ), sync frequency, initial load (None,
  Small, Medium, Large = 0 / 50 / 550 / 5,500 GB, the middle of each band),
  Azure Data Factory (sources on-premises; pipeline complexity: Simple copy =
  2 min and 2 activity runs, Standard = 5 and 3, Complex = 15 and 6, which
  sets the copy duration and activity runs in Advanced settings, "Custom" when
  they don't match) and "Vendor plans" (Fivetran plan, Snowflake edition).
- **Derived inputs:** `ingInputs()` reads the form and `iDerive()` turns it
  into what `ingCalc()` reads: changed rows per type = number × the size
  band's rows per source (bands: 0.5 / 5 / 25 / 100 M a month, assumptions,
  editable in Advanced settings), total rows, each type's share of them, and,
  with auto-size, the Openflow runtime. `ingCalc()` itself is unchanged.
- **Openflow auto-size** (`ofAutoSize()`, assumption): under 20 M rows a month
  with daily syncs, Small runtime, 1 node, 8 h a day; up to 200 M, Medium, 1
  node, 24 h; up to 1,000 M, Medium, 2 nodes, 24 h; above, Large, 3 nodes,
  24 h. The card shows "Auto-sized: …". Changing the runtime size, nodes or
  hours in Advanced settings switches to "Manual" ("Use auto-size again"
  returns); choosing a preset or scenario turns auto-size back on. The BYOC
  infrastructure override doesn't change the mode.
- **Profiles** (`IPROFILES`, fields in `IPF`): Small, Medium (default) and
  Enterprise set the number of databases, SaaS / API apps and file sources,
  their typical sizes, the sync frequency and the self-hosted IR nodes (Small
  1, Medium 1–2, Enterprise 2–4). Low and High are derived again from those
  values (`withIProf()`), so with auto-size Openflow is sized for the low and
  high rows too.
- **Scenarios** (`ISCEN`, `iApplyScenario()`): reset every input to the
  page's default, apply the profile, then set every simple input. Editing any
  input afterwards clears the scenario (the export then says "Custom").

- **Prices:** the `ingestion` section of `prices.json`, read by `loadIng()`,
  with `FALLBACK_INGESTION` in `index.html` when the file can't be loaded (keep
  it in step by hand; the update script copies only `rates` into
  `FALLBACK_PRICES`). Openflow uses the Snowflake credit price from `rates`.
- **Rows by type:** number of sources × the typical size per source.
- **Azure Data Factory:** pipeline runs = connections × runs a day (1 / 4 / 24
  / 96) × active days. Cost = runs × activity runs per run ÷ 1,000 ×
  `adfRunsPer1000` + runs × copy minutes ÷ 60 × DIUs × `adfDiuHour` (Azure
  integration runtime). With "Sources on-premises" = Yes, it uses the
  self-hosted integration runtime instead: runs × activity runs per run ÷
  1,000 × `adfShirRunsPer1000` + runs × copy minutes ÷ 60 × the self-hosted
  copy-time multiplier (assumption, default ×2) × `adfShirMoveHour` (no DIUs;
  the DIU input is disabled), plus self-hosted IR nodes × an always-on VM per
  node: 730 × `adfShirVmHour` (4-vCPU Windows, D4s v5, East US), or the
  user's own monthly value per node.
  Capacity check (no effect on cost): if self-hosted copy hours ÷ 730 is more
  than nodes × concurrent copy jobs per node (assumption, default 8), the card
  shows a warning.
- **Fivetran:** for each type, connections × `tierCost(MAR per connection)`,
  where MAR per connection = the type's rows ÷ its connections, on the chosen
  plan's tiers (`base + perM × (MAR − fromM)`). Frequency doesn't change MAR. A
  connection with no rows costs nothing.
- **Airbyte:** credits = SaaS/API rows (M) × 6 + database GB × 4 + file GB × 4,
  with GB = rows (M) × row size (KB). Cost = base + max(0, credits − included)
  × credit price.
- **Snowflake Openflow:** vCPU (1 / 4 / 8) × nodes × hours a day × days ×
  `openflowCreditsPerVcpuHour` × the edition's credit price + BYOC
  infrastructure. Infrastructure, unless the user enters a value: 730 ×
  the management node's hourly price (`openflowByocInstances.mgmt`, m7i.2xlarge)
  + the runtime size's EC2 hourly price (m7i.xlarge / m7i.4xlarge /
  m7i.8xlarge) × nodes × hours a day × days, from `awsEc2Hour`. This is BYOC
  pricing; a Snowflake-hosted (SPCS) runtime is
  billed per instance (Table 1(f)) and isn't estimated. If the rate is null the
  card says "Rate needed" and is left out of the comparison.
- **Initial load (one-off, not in the monthly total):** Fivetran $0 (initial
  syncs are free MAR); Airbyte = credits for the GB, split like the monthly
  rows (API rows = GB ÷ row size), before included credits; ADF and Openflow not
  estimated.
- **Export sections:** Inputs (with the scenario name or "Custom", the
  sources with their sizes, the total rows and the Openflow sizing mode),
  Profile ranges, Assumptions, Results per tool, Cost range, Breakdown (each item for Low, Expected and High) and Prices used.
  Grid cells that aren't numbers (e.g. "Rate needed") are written as text.

## Project estimate (team mode)

A "Project estimate" panel at the end of the Discovery questions (`#d_team`),
for our team only: effort in man-days (MD), no prices or rates, no server and
no AI. Customers never see it.

- **Team mode:** `team=1` in the link, in the query string
  (`index.html?team=1#discovery…`) or in the hash (`#discovery?…&team=1`),
  turns it on for the browser tab (`sessionStorage`, key `dTeam`); `team=0`
  turns it off. `TEAM` holds the state, checked again by `route()`.
- **Model:** `estimation-model.json` (from the project-estimation Skill), with
  `FALLBACK_MODEL` in `index.html` when it can't be loaded (keep it in step by
  hand).
- **Calculation:** `emCalc(scope, model)` is a line-by-line port of the Skill's
  `estimate.py` `calculate()` without the cost part: activities (fixed + per
  unit, environments, private network, pipeline band, flag bonuses, then ×CDC
  and ×on-premises), the product of the complexity multipliers on Build,
  overheads as % of Build with role mixes normalised to the roles present,
  totals by role and phase rounded to 0.5 MD (the first largest bucket takes
  the rounding difference), and the range from `range_by_level` widened by
  `range_adjustments`. Checked against the Python on the Skill's example
  (338 MD, 270.5–456.5) and 400 random scopes.
- **Answers → model inputs** (`estScope()`): only questions shown for the
  chosen scope and level count. Each input is recorded as an assumption:
  "From answer", "Assumed" (a rule from other answers or company size) or
  "Model default" (no answer). Values and thresholds are in `ESTIMATE_RULES`.

  | Input | From | When missing |
  |---|---|---|
  | `db_sources`, `saas_sources`, `file_sources` | D1: one per ticked type (SQL Server, Oracle, Other databases, ERP = database; CRM, SaaS apps = SaaS / API; Files / Excel = file). D6 (band middle 2 / 4 / 8 / 12) tops up the total with SaaS / API sources | Typical for the company size (G2): 1/1/1, 2/2/1, 3/3/2, 5/5/3 |
  | `pipeline_band` | D11 | From the number of sources: up to 3 small, 15 medium, 60 large, more xlarge |
  | `environments` | D15 (QA / TEST = TEST) | DEV + PROD; DEV + TEST + PROD from 250 employees |
  | `subject_areas` | B4 (count) | 2 / 3 / 4 / 6 by company size |
  | `reports_*` | 3.5 per subject area, or the number of items in B5 if more; 40% simple, 40% medium, the rest complex | — |
  | `legacy_platforms` | D9 legacy platforms, when migrating | 1 |
  | `ai_use_cases`, `ai_data_types` | A1 ticks (at most 3); A4 ticks, with RAG | 1 |
  | `cdc` | D13 | Yes when there are database sources and D3 is Hourly / Near real-time, or D12 is hourly, event-driven or streaming |
  | `onprem` | G13 "Sources on-premises" or D9 "SQL Server (on-premises)" | With Data Platform: yes when D1 has SQL Server, Oracle or ERP |
  | `private_network` | G13 Private connectivity | No |
  | `realtime` | D3 Near real-time, D12 Real-time streaming, D4 Real-time / streaming or D1 IoT / streaming | No |
  | `data_quality` | D17 Data quality checks, B9 Not always / Often wrong, or G6 Poor data quality | No |
  | `governance` | D17 Data catalog or Lineage | No |
  | `migration` | D4 Warehouse migration or G4 Modernize legacy systems | No |
  | `central_semantic_model` | B13 | Yes (recommended) |
  | `rls` | B14 | Yes from 50 report users (B2) |
  | `embedding` | B16 Yes, or B7 Embedded | No |
  | `self_service` | B6 most users / power users | No |
  | `rag`, `agents`, `classic_ml` | A10; also A1 documents (RAG), A1 forecasting or anomalies (ML) | No |
  | `llmops` | A13 (not "None yet"), or A2 Pilots / In production | No |
  | `ai_sensitive` | A11 Yes or A12 Must stay in the EU | No |
  | `strict_compliance` | G11 SOC 2, NIS2, HIPAA or PCI-DSS | No |
  | `poor_data_quality` | B9 Not always / Often wrong, or G6 Poor data quality | No |
  | `many_stakeholders` | G7 names 4 or more roles | No |
  | `no_customer_team` | G9 None or G8 No one yet | No |
  | `aggressive_timeline` | No question (the start-date question was removed) | No, and "Timeline" is always a follow-up |
  | `multi_cloud` | G10 Undecided | No |
  | `answered_ratio` | The progress line's count (D8 counts as answered) | — |

- **Result** (`estBuild()`, one list of blocks drawn on the page, copied by
  "Copy estimate" as rich text and exported): Indicative estimate (total,
  range, confidence: Essential Low, Extended Medium, Deep High, one step lower
  below 80% answered, two below 50%), effort by phase, activity and role,
  proposed architecture (platform from points per signal in
  `platformRules`, "to be decided" with the options on a tie or no signal;
  cloud, ingestion, transformation, layers, environments, governance, BI tool,
  AI approach), assumptions (every input above plus the standard ones), risks
  (if-then, at most 8), dependencies on the customer, missing information and
  follow-up questions (assumed values first, then unanswered or "not sure"
  questions that affect the estimate, at most 12), implementation approach
  (phases with durations for a team of 3–5 people at 4 days a week, waves per
  scope) and complexity factors with the range reasons. Labelled "Indicative
  estimate — not a quote". Changing an answer, the scope or the level after
  generating shows "Generate estimate again".
- **Exports:** in team mode only, the Discovery export adds one section per
  block (keys `est_…`; grids with `left: true`), and the Excel Summary sheet
  adds the estimate's headline rows.

## Export

Each send box, and the estimator's export box, has an **Export** button (added
by `exportPanel()`) that opens an inline panel: which sections to include, and the format.

- Sections are listed per view in `EXPORTS`; all three formats are built from
  the same list. The panel's section list is refilled when the sections change
  (the discovery view's scope and level).
- **Excel (.xlsx):** built with ExcelJS, loaded only on the first Excel
  download. A "Summary" sheet, then one sheet per section (Question | Answer;
  "Prices used" has Price | Value | Region | Source).
- **PDF:** the chosen sections as the Copy summary tables, put in `#printout`
  and printed on their own (`body.exporting` print CSS).
- **CSV:** Section, Question, Answer, UTF-8 with BOM. Answers that start like a
  formula get a leading apostrophe.
- File name: "[Company] - Discovery questionnaire - YYYY-MM-DD", "[Company] -
  Running cost estimate - YYYY-MM-DD" or "[Company] - Data ingestion cost
  estimate - YYYY-MM-DD", "Draft" without a company.

## Files

- `index.html`: the whole page (HTML, CSS and JavaScript in one file).
- `discovery-questions.md`: the Discovery questionnaire's questions (the source
  for `DQ` in `index.html`).
  - The `SETTINGS` block at the top holds only the company name and the sales
    email.
  - Prices are loaded from `prices.json`. `FALLBACK_PRICES` in `index.html` is
    used only when that file can't be loaded, e.g. when the page is opened by
    double-click. The update script keeps it equal to `prices.json`; don't
    edit it by hand.
- `estimation-model.json`: the project estimate's model (man-days per
  activity, multipliers, overheads, role mixes and ranges), from the
  project-estimation Skill. Copy it into `FALLBACK_MODEL` in `index.html`
  after changing it.
- `prices.json`: current vendor list prices (USD).
  - Keys in `rates`: `dbxDbu`, `dbxSto`, `snowStd`, `snowEnt`, `snowBc`,
    `snowSto`, `fabCu`, `fabRes`, `fabSto`.
  - Keys in `ingestion`, used by the data ingestion estimator:
    - Updated by the script: `adfRunsPer1000` (Azure Data Factory
      orchestration, $ per 1,000 activity runs) and `adfDiuHour` (cloud data
      movement, $ per DIU-hour), Azure integration runtime, East US; and
      `adfShirRunsPer1000` ($ per 1,000 activity runs) and `adfShirMoveHour`
      ($ per hour of copy time), self-hosted integration runtime, East US.
    - Entered by hand: `fivetranPlan` (default plan), `fivetranTiers`
      (`standard`, `enterprise`, `businessCritical`: lists of `{fromM, toM,
      base, perM}`, `toM` null for the last tier; source: Fivetran Service
      Consumption Table v11, 1 Nov 2026, to verify), `airbyteBase`,
      `airbyteIncludedCredits`, `airbyteCreditPrice`,
      `airbyteCreditsPerMRowsApi`, `airbyteCreditsPerGbDb`,
      `airbyteCreditsPerGbFiles` (Airbyte pricing page and credit table) and
      `openflowCreditsPerVcpuHour` (0.0225: Openflow BYOC deployment, Snowflake
      Service Consumption Table effective 18 Dec 2026, Table 1(h);
      `openflowSource`).
    - Also by hand (assumptions' price inputs): `adfShirVmHour` (Azure Retail
      Prices API, D4s v5 Windows, East US; `adfShirVmSource`), `awsEc2Hour`
      (AWS on-demand Linux, us-east-1, for m7i.xlarge, 2xlarge, 4xlarge and
      8xlarge; `awsEc2Source`, `awsEc2Date`) and `openflowByocInstances` (the
      EC2 types in Snowflake's Openflow BYOC docs).
  - `ingestionUpdated`: the date the hand-entered ingestion prices were last
    checked, `YYYY-MM-DD`.
  - `updated`: the date of the last change, `YYYY-MM-DD`.
- `scripts/update_prices.py`: reads Microsoft's public Azure Retail Prices
  API.
  - Covers Fabric CU-hour, the Fabric reservation discount, OneLake, Databricks
    Premium Serverless SQL DBU and ADLS Gen2 hot storage (into `rates`), and
    Azure Data Factory orchestration and data movement for the Azure and the
    self-hosted integration runtime (into `ingestion`).
  - Ignores $0 rows. Data Factory uses the "Cloud" SKU (Azure integration
    runtime) and the "Self Hosted" SKU, not Managed VNET.
  - Values outside a sanity range are never applied.
  - Then copies all prices and `updated` from `prices.json` into the
    `FALLBACK_PRICES` line of `index.html` (every run, so hand edits to
    Snowflake prices are copied too).
  - Uses only the Python standard library.
- `.github/workflows/update-prices.yml`: runs the script on the 1st of every
  month, or manually from Actions.
  - Commits `prices.json` and `index.html` directly when either changes;
    GitHub Pages then republishes.
  - In January and July it opens an issue reminding us to check Snowflake,
    Fivetran, Airbyte and Snowflake Openflow prices, which have no API.

## Rules

- **Only official vendor list prices.** Never add custom or negotiated discounts.
  - "1-year commitment" applies only Microsoft's published Fabric reservation
    discount.
  - Databricks and Snowflake show list price, with a note that discounts are
    negotiated.
- **Snowflake has no price API.** Its prices are updated by hand in
  `prices.json`. Neither do Fivetran, Airbyte or Snowflake Openflow.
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
