# Business Calculation Demo

**Fictional demonstration — all data and business rules are invented. Not for actual accounting or payroll.**

A simple spreadsheet tool for routine business calculations. Upload an Excel workbook, check the totals and any input errors, view results by customer or staff member, and download a report.

I built this demo after working on a spreadsheet tool for my mum's small business. It shows the approach using a new, invented example. The company records, original calculations, and compensation policies are not included. The sample data was made up from scratch. Version: **0.1.0-demo**.

## Try it on your Mac

You only need **Python 3.12 or newer**. Node.js, npm, an AI account, and an API key are not needed to try the app.

1. On this repository's GitHub page, click **Code → Download ZIP**. Unzip it in Finder.
2. Open **Terminal** with **Command + Space**, type `Terminal`, and press Return.
3. Type `cd` followed by a space. Drag the unzipped project folder from Finder into Terminal, then press Return. This opens Terminal in the correct folder, even if its name has spaces.
4. Paste this command and press Return:

   ```sh
   bash scripts/start_mac.sh
   ```

   The launcher checks Python, creates a project-only `.venv`, installs the runtime packages, and starts the app. The first run needs an internet connection for the package download. If Python is missing or too old, install a stable version from [Python's macOS downloads](https://www.python.org/downloads/macos/), reopen Terminal, and try again.

5. Keep Terminal open. Open **http://127.0.0.1:5050** in Safari or Chrome, then click **Use fictional sample**.

You should see **26,300.00 DCU revenue**, **6,000.00 DCU profit**, **22.81% margin**, **256.00 DCU fictional commission**, and one warning for **DEMO-004**. Try the **Customers** and **Staff** views, then **Download report**. That is enough to test the main flow without providing any data.

Press **Control + C** in Terminal to stop the app. To start it again, run the same command. If port 5050 is busy, run `bash scripts/start_mac.sh 5051` and open **http://127.0.0.1:5051** instead.

For the upload test, exact expected results, and common errors, see the [step-by-step Mac guide](docs/MAC_QUICKSTART.md).

## Why I built it

In a small business, a task can be repetitive without being large enough to justify hiring someone to automate it. People keep doing the calculations by hand or repeating the same steps in Excel because that seems cheaper than building a separate tool.

AI coding assistance changed that calculation for me. It helped me turn a specific need into a working program with a small amount of development time. Much of the work was talking with my mum about what the tool should do, setting it up, and fixing problems that appeared when it was used.

The staff using the finished tool don't need to learn programming or become familiar with AI. Someone still needs to understand the business process, check the calculations, and maintain the software. The tool gives the rest of the team a straightforward way to do the task.

That is the use of AI I wanted to explore: making small improvements affordable enough to build. A small company can choose a narrow problem it understands well and make that part of its work easier.

AI was used to help develop the software. The demo itself runs ordinary Python calculations and does not call an AI service.

## What it does

- **Check the input:** identify missing amounts, duplicate orders, and unsupported workbook content before calculating anything.
- **Calculate the results:** show revenue, costs, profit, margin, and a made-up commission estimate for the demo.
- **See the breakdown:** switch between individual orders, customer totals, and staff totals.
- **Explain unusual results:** show a warning when an order has zero revenue and its margin cannot be calculated.
- **Take the report away:** download the results, groupings, and warnings as a new Excel workbook.
- **Try it without your own files:** use the built-in fictional sample or download a sample to test the upload flow.

The stack is Python 3.12+, Flask, openpyxl, defusedxml, and an accessible HTML/CSS/JavaScript interface. ESLint checks the frontend; esbuild makes a small optional bundle. The interface uses native browser APIs because a framework is unnecessary for this scope.

## Developer setup

The Mac quick start above is sufficient to run the app. The commands below also install development tools and build the optional frontend bundle. Use Python 3.12+ and Node.js 20.19+ for these checks.

```sh
python3 -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell: create with py -3 -m venv .venv, then .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
npm ci
npm run lint
npm run build
python -m reporting_demo
```

This manual start uses **http://127.0.0.1:5000**. The Mac launcher uses port **5050**; you can choose a different port if needed. To choose another port manually, run `python -m reporting_demo --port 5051`. The server binds to localhost, with debugging and the reloader disabled. The source interface works without a frontend build; when present, `web-build` is served instead. Do not expose the development server publicly.

Select **Use fictional sample** for an immediate preview, or **Download sample workbook** to try the full upload flow. Only use manufactured data. [Demo walkthrough](docs/DEMO.md).

## The invented input

One data sheet named `DemoOrders` with this exact ordered header row:

```text
order_id, customer_id, staff_id, revenue, direct_cost, processing_cost
```

These are worksheet columns, not a CSV upload format. The sample also includes a visible `Notes` sheet. All money uses **demo currency units (DCU)**. A workbook may contain up to 1,000 orders; file size is limited to 4 MiB. Monetary inputs must be finite, nonnegative, at most 999999999.99, with no more than two decimal places. Losses are valid when costs exceed revenue. Missing amounts are errors, never silently changed to zero. Empty rows are skipped. Duplicate order IDs, formulas, hyperlinks, hidden content, and extra sheets/columns are rejected. The optional Notes sheet is limited to 30 rows and six columns.

## Entire fictional calculation model

1. `profit = revenue − direct_cost − processing_cost`.
2. `margin = profit / revenue` for positive revenue; otherwise **N/A** with a warning.
3. Commission is a **fabricated 4%** of each order's positive profit, and zero for loss or zero profit.
4. Round each order's commission to two decimals using `Decimal` and `ROUND_HALF_UP`, **then sum** those commissions.
5. Group profits are summed; group/overall margins use total profit divided by total revenue. Order margin percentages are never averaged.

The 4% constant is invented. It is not a description, approximation, or configurable version of an actual compensation policy.

| Invented order | Customer | Staff | Revenue | Direct cost | Processing cost | Profit | Margin | Fictional commission |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| DEMO-001 | Demo Customer A | Demo Staff 01 | 12,500.00 | 8,000.00 | 500.00 | 4,000.00 | 32.00% | 160.00 |
| DEMO-002 | Demo Customer B | Demo Staff 02 | 9,600.00 | 7,000.00 | 200.00 | 2,400.00 | 25.00% | 96.00 |
| DEMO-003 | Demo Customer A | Demo Staff 01 | 4,200.00 | 4,500.00 | 100.00 | −400.00 | −9.52% | 0.00 |
| DEMO-004 | Demo Customer C | Demo Staff 02 | 0.00 | 0.00 | 0.00 | 0.00 | N/A | 0.00 |

**Totals:** revenue 26,300.00; direct cost 19,500.00; processing cost 800.00; profit 6,000.00; margin 22.81%; commission **256.00 DCU**. Applying 4% to net profit would yield 240.00, which is not this invented rule.

| Invented group | Revenue | Profit | Margin | Commission |
| --- | ---: | ---: | ---: | ---: |
| Demo Customer A | 16,700.00 | 3,600.00 | 21.56% | 160.00 |
| Demo Customer B | 9,600.00 | 2,400.00 | 25.00% | 96.00 |
| Demo Customer C | 0.00 | 0.00 | N/A | 0.00 |
| Demo Staff 01 | 16,700.00 | 3,600.00 | 21.56% | 160.00 |
| Demo Staff 02 | 9,600.00 | 2,400.00 | 25.00% | 96.00 |

The boundary tests include 0.12 DCU profit → 0.00 commission and 0.13 → 0.01. Two such 0.13 orders produce 0.02 after per-order rounding. A model-level exact half-cent tie also checks `ROUND_HALF_UP` (the workbook parser only accepts cents).

[Input workbook](examples/fictional-calculation-orders.xlsx) · [Invalid fictional example](examples/fictional-calculation-invalid.xlsx) · [Expected report](examples/fictional-calculation-results.xlsx) · [Hand-authored arithmetic oracle](examples/expected.json)

## Verify

```sh
python -m scripts.generate_samples
python -m pytest -q
ruff check .
ruff format --check .
npm run lint
npm run build
python scripts/audit_public.py
```

The generator checks its result against hand-authored `expected.json` and produces deterministic workbook bytes with neutral metadata. Tests inspect the actual exported cells, not only the JSON preview. The audit checks a publication allowlist, XLSX internals, generic secret patterns, build output, and local Git objects where present. Automated checks complement manual review; they cannot prove the absence of every possible disclosure.

## Privacy and limits

- The input file is held in memory per request, including multipart file parsing; no uploaded workbook or generated report is written to a server directory or database. Export revalidates the input in a new request. There is no report token or persistent download store.
- Request references are released after processing and the HTTP response. Python/OS memory reclamation is not secure erasure; swap, crash dumps, browser/download history, and files you save are outside this guarantee.
- The browser holds the selected workbook and preview until cleared/replaced or the tab is closed. **Clear report** removes the selected file reference and visible report. Browser memory reclamation is not guaranteed.
- Responses request `no-store`. No workbook content, original filenames, or request details are intentionally logged. The local development server may still print startup messages.
- XML/archive limits, formula rejection, literal-text exports, local host/origin checks, and a content security policy reduce common risks. They do not make this a production service or a hardened upload sandbox.
- No authentication, production deployment, real payroll logic, real accounting guarantees, currency conversion, external integrations, or telemetry is included. Do not upload private records or expose this app to a network.

See the [Mac quick start](docs/MAC_QUICKSTART.md), [maintenance](docs/MAINTENANCE.md), and [publication/licensing status](NOTICE.md). No license is granted by this repository; confirm publication rights before changing visibility.
