#!/usr/bin/env python3
"""Refresh prices.json from Microsoft's public Azure Retail Prices API.

What is checked automatically (no login, no API key, free):
  - Microsoft Fabric: pay-as-you-go price per CU-hour, 1-year reservation discount, OneLake storage
  - Azure Databricks: Premium Serverless SQL price per DBU
  - Azure Data Lake Storage Gen2 (hot, LRS): used as Databricks storage
  - Azure Data Factory: orchestration per 1,000 activity runs and data movement,
    on the Azure integration runtime (per DIU-hour) and on the self-hosted
    integration runtime (per hour), saved under "ingestion" in prices.json

Snowflake publishes no price API, so its values are left unchanged and the
pull request reminds you to check https://www.snowflake.com/pricing/ by hand.

Every value found is checked against a sensible range. A value outside the
range, or one that could not be found, is reported and NOT written. The script
edits prices.json, then copies its prices into FALLBACK_PRICES in index.html
(used when prices.json can't be loaded), so the two always match. The GitHub
workflow saves both files and GitHub Pages republishes.

Uses only the Python standard library. Run locally with:
    python scripts/update_prices.py
"""
import datetime, json, os, re, statistics, sys, urllib.parse, urllib.request

API = "https://prices.azure.com/api/retail/prices"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRICES = os.path.join(ROOT, "prices.json")
PAGE = os.path.join(ROOT, "index.html")
FALLBACK_LINE = re.compile(r"^const FALLBACK_PRICES = \{.*\};", re.M)
SUMMARY = os.path.join(ROOT, "price-check-summary.md")

# Regions used for the estimates. Change them here if you want EU prices,
# e.g. "westeurope" or "northeurope" (and update the note on the page).
FABRIC_REGION = "westus2"
DATABRICKS_REGION = "eastus"
STORAGE_REGION = "eastus"
ADF_REGION = "eastus"

# Sensible ranges: anything outside is treated as a parsing mistake.
RANGES = {
    "fabCu": (0.05, 1.0),     # USD per CU-hour
    "fabRes": (10, 70),       # percent saved with a 1-year reservation
    "fabSto": (5, 80),        # USD per TB per month
    "dbxDbu": (0.2, 3.0),     # USD per DBU
    "dbxSto": (5, 80),        # USD per TB per month
    "adfRunsPer1000": (0.2, 5),   # USD per 1,000 activity runs
    "adfDiuHour": (0.05, 2),      # USD per DIU-hour
    "adfShirRunsPer1000": (0.2, 5),   # USD per 1,000 activity runs, self-hosted IR
    "adfShirMoveHour": (0.01, 1),     # USD per hour of copy time, self-hosted IR
}
LABELS = {
    "fabCu": "Fabric pay-as-you-go, $ per CU-hour",
    "fabRes": "Fabric 1-year reservation discount, %",
    "fabSto": "OneLake storage, $ per TB/month",
    "dbxDbu": "Databricks Serverless SQL, $ per DBU",
    "dbxSto": "Databricks storage (ADLS Gen2 hot), $ per TB/month",
    "adfRunsPer1000": "Data Factory orchestration, $ per 1,000 activity runs",
    "adfDiuHour": "Data Factory cloud data movement, $ per DIU-hour",
    "adfShirRunsPer1000": "Data Factory orchestration (self-hosted IR), $ per 1,000 activity runs",
    "adfShirMoveHour": "Data Factory data movement (self-hosted IR), $ per hour",
}
# The prices.json section each value is saved in ("rates" unless listed here).
GROUPS = {k: "ingestion" for k in ("adfRunsPer1000", "adfDiuHour", "adfShirRunsPer1000", "adfShirMoveHour")}


def query(filt):
    """Return every API row matching an OData filter (follows paging)."""
    url = API + "?" + urllib.parse.urlencode({"currencyCode": "USD", "$filter": filt})
    rows = []
    while url:
        with urllib.request.urlopen(url, timeout=60) as r:
            data = json.load(r)
        rows += data.get("Items", [])
        url = data.get("NextPageLink")
    return rows


def has(row, *words, field="meterName"):
    text = (row.get(field) or "").lower()
    return all(w.lower() in text for w in words)


def per_hour_factor(unit):
    """'1 Hour' -> 1, '100 Hours' -> 100, '1/Month' etc -> None."""
    m = re.match(r"^\s*(\d+)\s*hours?\s*$", unit or "", re.I)
    return int(m.group(1)) if m else None


def per_k_factor(unit):
    """'1K' -> 1000, '10K' -> 10000, '1' -> 1, 'Hour' etc -> None."""
    m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*(K?)\s*$", unit or "", re.I)
    return float(m.group(1)) * (1000 if m.group(2) else 1) if m else None


def per_gb_month(unit):
    return bool(re.match(r"^\s*1\s*GB/Month\s*$", unit or "", re.I))


def fabric(found, notes, fetch=query):
    rows = fetch(f"serviceName eq 'Microsoft Fabric' and armRegionName eq '{FABRIC_REGION}'")
    rows = [r for r in rows if (r.get("unitPrice") or 0) > 0]  # ignore free or placeholder rows
    payg, reserved = [], []
    for r in rows:
        sku = (r.get("skuName") or "").strip()
        m = re.fullmatch(r"F(\d+)", sku)
        if r.get("type") == "Consumption" and m:
            f = per_hour_factor(r.get("unitOfMeasure"))
            if f:
                payg.append(r["unitPrice"] / f / int(m.group(1)))
        elif r.get("type") == "Reservation" and (r.get("reservationTerm") or "").lower().startswith("1 year"):
            # Reservation rows name the SKU in different fields, e.g. "F64" or "F64 Reservation".
            text = " ".join(str(r.get(k) or "") for k in ("skuName", "armSkuName", "meterName", "productName"))
            m2 = re.search(r"\bF(\d+)\b", text)
            if m2:
                reserved.append((int(m2.group(1)), r["unitPrice"], r.get("unitOfMeasure") or ""))
    # Some regions publish the capacity as a single per-CU meter instead of per SKU.
    if not payg:
        for r in rows:
            f = per_hour_factor(r.get("unitOfMeasure"))
            if r.get("type") == "Consumption" and f and has(r, "capacity") and has(r, "cu"):
                payg.append(r["unitPrice"] / f)
    if payg:
        cu = statistics.median(payg)
        found["fabCu"] = round(cu, 4)
        disc = []
        for cus, price, unit in reserved:
            # Azure lists a reservation's price as the total for the term, even when the
            # unit says "1 Hour". A price smaller than one day of pay-as-you-go is hourly.
            yearly = price if price > cu * cus * 24 else price * 24 * 365
            d = 1 - yearly / (cu * cus * 24 * 365)
            if 0 < d < 1:
                disc.append(d)
        if disc:
            found["fabRes"] = round(statistics.median(disc) * 100, 1)
        else:
            notes.append("Fabric reservation price not found, discount left unchanged (Microsoft publishes about 41%).")
    else:
        notes.append("Fabric capacity price not found.")
    sto = [r for r in rows if r.get("type") == "Consumption" and has(r, "onelake") and has(r, "storage")
           and not has(r, "cool") and not has(r, "cold") and not has(r, "cache") and not has(r, "bcdr")
           and per_gb_month(r.get("unitOfMeasure")) and not r.get("tierMinimumUnits")]
    if sto:
        found["fabSto"] = round(min(r["unitPrice"] for r in sto) * 1000, 2)
    else:
        notes.append("OneLake storage price not found.")

def databricks(found, notes, fetch=query):
    rows = fetch(f"serviceName eq 'Azure Databricks' and armRegionName eq '{DATABRICKS_REGION}'")
    hits = [r for r in rows if r.get("type") == "Consumption" and (r.get("unitPrice") or 0) > 0
            and has(r, "premium") and has(r, "serverless", "sql") and has(r, "dbu")
            and not has(r, "free") and not has(r, "trial") and per_hour_factor(r.get("unitOfMeasure"))]
    if hits:
        # The most common price; ignores odd promotional rows.
        found["dbxDbu"] = round(statistics.median(r["unitPrice"] / per_hour_factor(r["unitOfMeasure"]) for r in hits), 4)
    else:
        notes.append("Databricks Premium Serverless SQL DBU price not found.")

def storage(found, notes, fetch=query):
    rows = fetch(f"serviceName eq 'Storage' and armRegionName eq '{STORAGE_REGION}' and meterName eq 'Hot LRS Data Stored'")
    hits = [r for r in rows if r.get("type") == "Consumption" and has(r, "data lake storage gen2", field="productName")
            and per_gb_month(r.get("unitOfMeasure")) and not r.get("tierMinimumUnits") and (r.get("unitPrice") or 0) > 0]
    if hits:
        found["dbxSto"] = round(min(r["unitPrice"] for r in hits) * 1000, 2)
    else:
        notes.append("ADLS Gen2 hot storage price not found.")


def sync_fallback(cur, notes, page=PAGE):
    """Copy the prices from prices.json into FALLBACK_PRICES in index.html.
    Runs every time, so hand edits to prices.json (Snowflake) are copied too.
    Returns True if index.html changed."""
    rates = ",".join(f"{k}:{json.dumps(v)}" for k, v in cur["rates"].items())
    line = f'const FALLBACK_PRICES = {{updated:{json.dumps(cur["updated"])},rates:{{{rates}}}}};'
    with open(page, encoding="utf-8", newline="") as f:
        html = f.read()
    found = FALLBACK_LINE.findall(html)
    if len(found) != 1:
        notes.append("FALLBACK_PRICES line not found in index.html (or found more than once), so it was not updated.")
        return False
    if found[0] == line:
        return False
    with open(page, "w", encoding="utf-8", newline="") as f:
        f.write(FALLBACK_LINE.sub(lambda m: line, html, count=1))
    return True


def data_factory(found, notes, fetch=query):
    rows = fetch(f"serviceName eq 'Azure Data Factory v2' and armRegionName eq '{ADF_REGION}'")
    # Ignore $0 rows. The Azure integration runtime is the "Cloud" SKU; the self-hosted one is "Self Hosted"
    # (Managed VNET rows are skipped).
    rows = [r for r in rows if r.get("type") == "Consumption" and (r.get("unitPrice") or 0) > 0
            and not r.get("tierMinimumUnits")]
    for sku, runs_key, move_key, move_label, ir in (
            ("cloud", "adfRunsPer1000", "adfDiuHour", "cloud data movement price (DIU-hour)", "Azure integration runtime"),
            ("self hosted", "adfShirRunsPer1000", "adfShirMoveHour", "self-hosted data movement price (per hour)", "self-hosted integration runtime")):
        ir_rows = [r for r in rows if (r.get("skuName") or "").strip().lower() == sku]
        runs = [r["unitPrice"] / per_k_factor(r.get("unitOfMeasure")) * 1000 for r in ir_rows
                if has(r, "orchestration", "activity run") and per_k_factor(r.get("unitOfMeasure"))]
        if runs:
            found[runs_key] = round(statistics.median(runs), 4)
        else:
            notes.append(f"Data Factory orchestration price ({ir}) not found.")
        move = [r["unitPrice"] / per_hour_factor(r.get("unitOfMeasure")) for r in ir_rows
                if has(r, "data movement") and not has(r, "vnet") and per_hour_factor(r.get("unitOfMeasure"))]
        if move:
            found[move_key] = round(statistics.median(move), 4)
        else:
            notes.append(f"Data Factory {move_label} not found.")


def main(fetch=query, today=None, page=PAGE):
    with open(PRICES, encoding="utf-8") as f:
        cur = json.load(f)
    found, notes = {}, []
    for step in (fabric, databricks, storage, data_factory):
        try:
            step(found, notes, fetch)
        except Exception as e:  # network problems, API changes
            notes.append(f"{step.__name__}: could not read the Azure price API ({e}).")

    changed, rejected = [], []
    for k, v in found.items():
        group = cur.setdefault(GROUPS.get(k, "rates"), {})
        lo, hi = RANGES[k]
        if not lo <= v <= hi:
            rejected.append(f"| {LABELS[k]} | {group.get(k, '—')} | {v} | outside the expected range {lo}-{hi}, not applied |")
            continue
        if k not in group or abs(v - group[k]) > 1e-9:
            changed.append(f"| {LABELS[k]} | {group.get(k, '—')} | **{v}** |")
            group[k] = v

    today = today or datetime.date.today().isoformat()
    if changed:
        cur["updated"] = today
    page_changed = sync_fallback(cur, notes, page)
    lines = [f"Automatic price check, {today}. Source: Azure Retail Prices API (prices.azure.com).", ""]
    if changed:
        lines += ["### Prices that changed", "", "| Price | Before | Now |", "|---|---|---|", *changed, ""]
    else:
        lines += ["No Azure-based prices changed.", ""]
    if page_changed:
        lines += ["FALLBACK_PRICES in index.html updated to match prices.json.", ""]
    if rejected:
        lines += ["### Values that looked wrong (not applied)", "", "| Price | Current | Found | Why |", "|---|---|---|---|", *rejected, ""]
    if notes:
        lines += ["### Notes", "", *[f"- {n}" for n in notes], ""]
    lines += ["### Check by hand", "",
              "- Snowflake has no price API. Compare `snowStd`, `snowEnt`, `snowBc` and `snowSto` with "
              "https://www.snowflake.com/pricing/ (AWS US East) and edit prices.json on GitHub if needed.",
              "- Fivetran, Airbyte and Snowflake Openflow have no price API either: check their pricing pages "
              "twice a year (the January and July reminder issue lists them).",
              "- Only official vendor list prices are used.", ""]
    with open(SUMMARY, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    if changed:
        with open(PRICES, "w", encoding="utf-8") as f:
            json.dump(cur, f, indent=2)
            f.write("\n")
    print("\n".join(lines))
    # Tell the workflow whether there is anything to commit.
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write(f"changed={'true' if changed or page_changed else 'false'}\n")
    return changed, rejected, notes


if __name__ == "__main__":
    sys.exit(0 if main() is not None else 1)
