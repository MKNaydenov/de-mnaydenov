# Discovery questionnaire: question bank

This file is the source for the Discovery questionnaire in `index.html`.
Edit it to add, remove or reword questions, then ask Claude Code to update
the page from it.

## How the questionnaire works

**Scope:** the customer picks one or more of:
- `data`: Data Platform
- `bi`: BI & Analytics
- `ai`: AI & GenAI

General questions (`general`) are always shown.

**Level:** the customer picks one level. Levels add up: Extended includes
Essential, and Deep Dive includes both.
- `E`: Essential. Minimum set for a first assessment, about 5 minutes.
- `X`: Extended. More precise scope, about 10–15 minutes.
- `D`: Technical Deep Dive. For IT specialists, architects and our
  consultants.

**Question types:** `single` (dropdown), `multi` (checkboxes, with an
optional "Other" text box), `text` (auto-growing text box with a character
limit), `number`.

Every question has a short grey hint in plain language.

---

## General (always shown)

### Essential (E)
| ID | Question | Type | Options | Hint |
|---|---|---|---|---|
| G1 | Industry | single | Retail; Manufacturing; Finance and insurance; Healthcare; Public sector; Technology; Energy and utilities; Other | Your main line of business. |
| G2 | Company size | single | Under 50; 50–250; 250–1,000; Over 1,000 employees | Approximate number of employees. |
| G3 | Your role | single | Management; Finance; Operations; Sales / Marketing; IT / Data; Other | So we know which questions matter most to you. |
| G4 | What would you like to achieve? | multi | Faster decisions; Save time on reporting; One version of the truth; Lower costs; Modernize legacy systems; Use AI; Share data with customers or partners | Tick all that apply. |
| G5 | When would you like to start? | single | Within 3 months; 3–6 months; 6–12 months; Just exploring | A rough timeline is fine. |
| G6 | Is there a budget? | single | Yes, approved; Being planned; Not yet; Don't know | Helps us propose the right first step. |

### Extended (X)
| ID | Question | Type | Options | Hint |
|---|---|---|---|---|
| G7 | Main challenges today | multi | Slow reports; High costs; Data in many systems; Poor data quality; Manual work / spreadsheets; New reports take too long; Growing data volumes; High maintenance effort; Security / compliance; No AI / ML yet; Other | What isn't working well today. Tick all that apply. |
| G8 | Who else is involved in the decision? | text (200) | | Roles are enough, e.g. CFO, IT manager. |
| G9 | Who will support the project technically? | single | Our own IT team; An external partner; No one yet; Don't know | Who would help set up and run the new solution. |
| G10 | Size of your internal data / IT team | single | None; 1–3 people; 4–10; More than 10 | People who work with data or BI today. |

### Technical Deep Dive (D)
| ID | Question | Type | Options | Hint |
|---|---|---|---|---|
| G11 | Preferred cloud | single | Microsoft Azure; AWS; Google Cloud; Undecided | Where you'd like the platform to run. |
| G12 | Compliance requirements | multi | GDPR; Data must stay in the EU; ISO 27001; SOC 2; NIS2; HIPAA; PCI-DSS; None / not sure | Rules your data must follow. |
| G13 | Identity provider / single sign-on | single | Microsoft Entra ID; Okta; Google; Other; None | How your users sign in to company systems. |
| G14 | Network requirements | multi | Private connectivity (Private Link / VPN); Sources on-premises; IP restrictions; None / not sure | Tick what applies to how your systems connect. |

### All levels
| ID | Question | Type | Hint |
|---|---|---|---|
| G15 | Anything else we should know? | text (500) | Key requirements, what must work in a trial, who will join the meeting. |

---

## Data Platform (`data`)

### Essential (E)
| ID | Question | Type | Options | Hint |
|---|---|---|---|---|
| D1 | Where is your data kept today? | multi | SQL Server; Oracle; Other databases; ERP (SAP, Dynamics…); CRM (Salesforce, Dynamics…); Files / Excel; SaaS apps; IoT / streaming; Not sure | The systems your data comes from. |
| D2 | Approximate total data volume | single | Under 100 GB; 100 GB – 1 TB; 1–10 TB; 10–100 TB; Over 100 TB; Don't know | A rough estimate is fine. |
| D3 | How up to date must your data be? | single | Monthly; Weekly; Daily; Hourly; Near real-time | How fresh the numbers need to be. |

### Extended (X)
| ID | Question | Type | Options | Hint |
|---|---|---|---|---|
| D4 | Primary workload focus | single | BI and SQL analytics; Data prep and analytics; Data pipelines (Spark); Real-time / streaming; Warehouse migration; AI and machine learning; Other | What you mainly use data for. |
| D5 | How does data get from one system to another today? | single | Someone copies it by hand; Transferred automatically on a schedule; Our IT team runs scripts; Don't know | How data moves between your systems today. |
| D6 | How many systems need to share data? | single | 1–2; 3–5; 6–10; More than 10 | Systems that need to exchange data with each other. |
| D7 | Expected data growth per year | single | Under 20%; 20–50%; Over 50%; Not sure | How fast your data volume is growing. |
| D8 | **Quick cost estimate** | block | The existing 6 workload inputs (storage, compute hours, active days, environment size, governance, purchasing) and the 3 cost cards, unchanged. Add a link: "Need a detailed breakdown? Open the running cost estimator →". | Shown at levels X and D. |

### Technical Deep Dive (D)
| ID | Question | Type | Options | Hint |
|---|---|---|---|---|
| D9 | Current data platform | multi | SQL Server (on-premises); Oracle; Teradata; Hadoop; Azure Synapse; Databricks; Snowflake; Microsoft Fabric; BigQuery; Redshift; None | Platforms you already use for data storage or processing. |
| D10 | How are pipelines orchestrated today? | multi | Azure Data Factory; SSIS; Apache Airflow; Databricks Workflows; Fabric Data Factory; Custom scripts / cron; Manual; None yet | The tools that schedule and run your data loads. |
| D11 | Number of pipelines or scheduled jobs | single | Under 10; 10–50; 50–200; Over 200 | Approximate number of scheduled data loads. |
| D12 | How do pipelines run? | multi | Scheduled batch (daily); Frequent batch (hourly); Event-driven / triggered; Real-time streaming | How and how often your pipelines are triggered. |
| D13 | Is change data capture (CDC) needed? | single | Yes; No; Not sure | Loading only changed rows from source databases. |
| D14 | Medallion / layered architecture (Bronze, Silver, Gold) | single | Already in use; Planned; No; Not sure | Whether you keep data in raw, cleaned and business-ready layers. |
| D15 | Environments needed | multi | DEV; QA / TEST; PROD | Separate environments for development, testing and production. |
| D16 | How long must data be kept? | single | Under 1 year; 1–3 years; 3–7 years; Over 7 years; Not sure | Legal or business retention requirements. |
| D17 | Data governance needs | multi | Data catalog; Lineage; Data quality checks; Master data management; None yet | Tools or processes to document and control your data. |
| D18 | Preferred ingestion tools | multi | Azure Data Factory; Fivetran; Airbyte; Snowflake Openflow; Other; No preference | Tools you'd like to use to load your data. |

D18 also shows a link, "Compare ingestion costs →", to the data ingestion cost estimator.

---

## BI & Analytics (`bi`)

### Essential (E)
| ID | Question | Type | Options | Hint |
|---|---|---|---|---|
| B1 | How are reports made today? | single | Manually in Excel; With a reporting tool (e.g. Power BI); Our IT team builds them; We don't really have reports | How reports are created today. |
| B2 | How many people need to see reports? | single | Under 10; 10–50; 50–200; 200–1,000; Over 1,000 | Everyone who views reports or dashboards. |
| B3 | What frustrates you most about reporting? | multi | Reports take too long; Numbers don't match between teams; Too much copy-paste in Excel; Can't find the data I need; Depend on IT for every change; Not available on mobile | Tick all that apply. |

### Extended (X)
| ID | Question | Type | Options | Hint |
|---|---|---|---|---|
| B4 | Which areas need reports first? | multi | Finance; Sales; Operations / supply chain; HR; Marketing; Management dashboards; Customer-facing reports | Business areas that need reports first. |
| B5 | Key KPIs or reports you need | text (300) | | E.g. monthly revenue by region, stock levels. |
| B6 | Should business users build their own reports? | single | Yes, most users; Some power users; No, a central team builds them; Not sure | Self-service reporting. |
| B7 | Where should reports be viewed? | multi | Web browser; Mobile; Microsoft Teams / SharePoint; Embedded in our app or portal; Email / PDF subscriptions | Where people should open and read reports. |
| B8 | Time spent each week preparing reports | single | Under 2 hours; 2–5 hours; 5–10 hours; More than 10 hours | Count everyone who prepares reports. A rough guess is fine. |
| B9 | How much do you trust your numbers? | single | Fully; Mostly; Not always; Often wrong | How confident you are in the numbers you use for decisions. |

### Technical Deep Dive (D)
| ID | Question | Type | Options | Hint |
|---|---|---|---|---|
| B10 | Current BI tools | multi | Power BI; Tableau; Qlik; Looker; SSRS; Excel only; Other; None | Reporting tools you use today. |
| B11 | Current BI licensing | single | Power BI Pro / Premium Per User; Fabric or Power BI Premium capacity; Licences for another tool; None; Not sure | How your current BI tool is licensed. |
| B12 | Report authors and viewers | number × 2 | Authors; Viewers | People who build reports vs. people who only view them. |
| B13 | Semantic model approach | single | One central semantic model; A model per report; Not sure | Shared definitions of measures like revenue. |
| B14 | Is row-level security needed? | single | Yes; No; Not sure | Users see only their own region, team, etc. |
| B15 | How often must report data refresh? | single | Daily; Several times a day; Near real-time (DirectQuery); Not sure | How fresh the numbers in reports need to be. |
| B16 | Reports for external users? | single | Yes, for customers or partners; No; Not sure | Embedding reports outside your company. |

---

## AI & GenAI (`ai`)

### Essential (E)
| ID | Question | Type | Options | Hint |
|---|---|---|---|---|
| A1 | What would you like to use AI for? | multi | Answer questions from our documents (assistant); Forecasting and predictions; Automating manual tasks; Customer service; Writing or summarizing text; Detecting anomalies or fraud; Not sure yet | Tick all that apply. |
| A2 | How far along are you with AI? | single | Just exploring; Some experiments; Pilots running; In production | Where you are with AI today. |
| A3 | Biggest concerns about AI | multi | Data privacy and security; Cost; Accuracy of answers; Skills in our team; Regulation (e.g. EU AI Act); None | What worries you most about using AI. |

### Extended (X)
| ID | Question | Type | Options | Hint |
|---|---|---|---|---|
| A4 | Which data would AI use? | multi | Documents (PDF, Word); Emails; Databases / structured data; Website or knowledge base; Images; Audio or call recordings | The kinds of data the AI would work with. |
| A5 | Who would use it? | multi | Employees; Customers; Partners | Who the AI solution is for. |
| A6 | Expected number of users | single | Under 50; 50–500; 500–5,000; Over 5,000 | Approximate number of people who would use it. |
| A7 | Describe 1–2 concrete use cases | text (500) | | What should the AI do, for whom, and with which data? |
| A8 | How would you measure success? | text (300) | | E.g. hours saved, faster answers, fewer errors. |

### Technical Deep Dive (D)
| ID | Question | Type | Options | Hint |
|---|---|---|---|---|
| A9 | Preferred AI platform or models | multi | Azure OpenAI; Microsoft Copilot (Microsoft 365 / Copilot Studio); Databricks Mosaic AI; Snowflake Cortex; Amazon Bedrock; Google Vertex AI; Open-source models; No preference | AI services you already use or would prefer. |
| A10 | Approach | multi | RAG over our own data; Fine-tuning; Agents / automated workflows; Classic machine learning; Not sure | How the AI solution would be built. |
| A11 | Is personal or sensitive data in scope? | single | Yes; No; Not sure | For example customer names, health or financial data. |
| A12 | Where must AI processing happen? | single | Must stay in the EU; No requirement; Not sure | Data residency for AI services. |
| A13 | Operations and monitoring needs | multi | Model versioning; Answer quality evaluation; Cost tracking; Human review of answers; None yet | How the AI solution should be monitored and controlled. |
| A14 | Expected requests per day | single | Under 1,000; 1,000–10,000; 10,000–100,000; Over 100,000 | Helps estimate AI running costs. |

---

## Approximate number of questions shown

| Level | General | + Data | + BI | + AI | All three scopes |
|---|---|---|---|---|---|
| Essential | 7 | +3 | +3 | +3 | 16 |
| Extended | 11 | +8 (incl. quick cost estimate) | +9 | +8 | 36 |
| Deep Dive | 15 | +18 | +16 | +14 | 63 |
