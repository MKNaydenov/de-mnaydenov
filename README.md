# Data platform cost estimate

A one-page questionnaire for customers. They answer a few questions, see an
estimated monthly cost for Databricks, Snowflake and Microsoft Fabric, and send
their answers to your sales team. Customers need no account and no login.

Everything here belongs to the company, not to one person:

| Part | Where it lives | Who controls it |
|---|---|---|
| Code and prices | A GitHub repository in your **company's GitHub organization** | Everyone you give access to the repository |
| Website and customer answers | A **Netlify** account created with a shared company email (e.g. `sales-ops@yourcompany.com`) | Whoever has that shared login |
| Price updates | A GitHub workflow that runs once a month or on demand | Anyone with write access to the repository |

No Claude account is needed for any of it, and all tools are free.

## What's in this folder

```
public/                      ← the website (only this folder is published)
  index.html                 ← the page customers see
  prices.json                ← the prices the estimates use
  _headers                   ← makes browsers always load the latest prices
scripts/update_prices.py     ← reads current Azure prices (Python, no extra packages)
.github/workflows/update-prices.yml  ← runs the price check monthly or on demand
netlify.toml                 ← tells Netlify to publish the public folder
```

---

## One-time setup (about 30 minutes)

### 1. Put your company name in the page

Open `public/index.html` in VS Code and replace **Your Company** in both places:
the top of the page and the consent sentence above the Send button. Also add a
link to your privacy policy next to the consent checkbox (GDPR).

### 2. Create the GitHub repository

1. On GitHub, open your **company organization** (create a free one if you
   don't have one) and click **New repository**. Make it **Private**.
2. Upload all files from this folder, including the hidden `.github` folder.
   The easiest way: install **GitHub Desktop** (free), add this folder as a
   repository and publish it to the organization. In VS Code, the built-in
   Source Control panel does the same.
3. In the repository, open **Settings → Actions → General → Workflow
   permissions**. Choose **Read and write permissions** and tick **Allow
   GitHub Actions to create and approve pull requests**. Save.
4. Under **Settings → Collaborators and teams**, give your team members access.
   Anyone with **Write** access can run the price check and approve price
   changes.

### 3. Publish the site on Netlify

1. Create a Netlify account at https://app.netlify.com/signup using a
   **shared company email**, not a personal one, and **Sign up with email**
   (not with a personal GitHub account).
2. **Add new project → Import an existing project → GitHub**, authorize
   Netlify for your company organization and pick the repository. Netlify reads
   `netlify.toml`, so there is nothing to configure. Click **Deploy**.
3. Open **Project configuration → Forms** and click **Enable form detection**.
   Then trigger a new deploy under **Deploys → Trigger deploy**, so Netlify
   finds the form.
4. Under **Project configuration → Notifications → Form submission
   notifications**, add an **Email notification** for the `discovery` form and
   enter your sales team's address. Each email contains every answer and the
   three estimates.
5. Optional: **Domain management → Add a domain**, e.g.
   `estimate.yourcompany.com`. HTTPS is added for free.
6. Open the site, send a test submission and check that the email arrives.

From now on, **every change merged into the repository publishes itself** within
a minute.

---

## Updating prices

### Automatically (Azure-based prices)

The workflow checks Microsoft's public Azure Retail Prices API for:

- **Microsoft Fabric:** price per CU-hour, the 1-year reservation discount, and
  OneLake storage
- **Azure Databricks:** the Premium Serverless SQL price per DBU
- **Azure Data Lake Storage Gen2:** hot storage, used for Databricks storage

It runs by itself on the 1st of every month. To run it now:

1. In the repository, open the **Actions** tab, then **Update prices**.
2. Click **Run workflow → Run workflow**.
3. Wait a minute. If any price changed, a pull request called **Price update
   for review** appears under **Pull requests**. It shows each old and new
   value.
4. Check it and click **Merge pull request**. Netlify publishes the new prices
   automatically.

If nothing changed, no pull request is opened. Values that look wrong (outside a
sensible range) are never applied; they're listed in the pull request instead.

### By hand (Snowflake, discounts, EU prices)

Snowflake publishes no price API. About twice a year, compare the Snowflake
values with https://www.snowflake.com/pricing/ (AWS US East):

1. In the repository, open `public/prices.json` and click the **pencil icon**.
2. Change the numbers. Keep the format, and update `"updated"` to today's date
   (`YYYY-MM-DD`).
3. Click **Commit changes**. The site updates within a minute.

| Key | Meaning |
|---|---|
| `dbxDbu` | Databricks Serverless SQL, $ per DBU |
| `dbxDisc` | Your negotiated Databricks commit discount, % (used for "1-year commitment") |
| `dbxSto` | Storage for Databricks, $ per TB per month |
| `snowStd`, `snowEnt`, `snowBc` | Snowflake $ per credit: Standard, Enterprise, Business Critical |
| `snowDisc` | Your negotiated Snowflake capacity discount, % |
| `snowSto` | Snowflake storage, $ per TB per month |
| `fabCu` | Fabric pay-as-you-go, $ per CU-hour |
| `fabRes` | Fabric 1-year reservation discount, % |
| `fabSto` | OneLake storage, $ per TB per month |

To use EU prices instead of US, change the three region names at the top of
`scripts/update_prices.py` (e.g. `westeurope`), set the Snowflake values for an
EU region, and change the note under the cost cards in `public/index.html`.

If `prices.json` is ever missing or broken, the page falls back to the prices
built into it, so customers never see an error.

---

## Working on it locally in VS Code

- Install the **Live Server** extension (free, MIT licence), right-click
  `public/index.html` and choose **Open with Live Server**. The Send button
  only works on Netlify, not locally.
- To run the price check on your computer: `python scripts/update_prices.py`
  (Python 3.9 or newer).

## Costs and limits

- **GitHub:** a free organization is enough. The price check uses about a
  minute of GitHub Actions time a month, well within the free allowance.
- **Netlify Free plan:** 300 credits a month. Form submissions use no credits.
  Each deploy uses 15 credits, so roughly 20 changes a month are covered. If
  credits run out, the site pauses until the next month and receives no
  submissions while paused.
- **Plans can change:** check Netlify's and GitHub's pricing pages now and then.

## When someone leaves

Nothing breaks. Remove their access to the GitHub organization, and change the
password of the shared Netlify account if they knew it.
