# A short fictional demonstration

**Fictional demonstration — all data and business rules are invented. Not for actual accounting or payroll.**

This demo shows a routine that staff could use without learning to code: upload a spreadsheet, check the results, and download a report. It is inspired by a tool I built for my mum's small business with AI coding assistance. The calculations below use four made-up orders and invented rules.

1. On a Mac, follow the [Mac quick start](MAC_QUICKSTART.md): run `bash scripts/start_mac.sh` from the project folder and open http://127.0.0.1:5050. A manual `python -m reporting_demo` start uses port 5000 instead.
2. Select **Use fictional sample**. The summary shows 26,300.00 DCU revenue, 6,000.00 DCU profit, 22.81% overall margin, and 256.00 DCU fictional commission.
3. Read the warning: **DEMO-004: Margin is N/A because revenue is zero.** DEMO-003 is a valid loss of 400.00 DCU and earns zero fictional commission.
4. Switch to **Customers**. Demo Customer A shows 16,700.00 revenue, 3,600.00 profit, 21.56% margin, and 160.00 commission. Switch to **Staff** to see the independently grouped view.
5. Select **Download report**. Open the new workbook: Notes, Orders, Customers, Staff, Summary, and Warnings are visible sheets. Notes states the fictional provenance and invented 4% rule.
6. Try the upload path: select **Download sample workbook**, choose that file with the upload control, and select **Validate & preview**. The results match the built-in sample.
7. Select **Try an invalid fictional sample**, upload that separate file, and validate it. The interface reports missing revenue in row 2; no partial report is produced.
8. Select **Clear report** to remove the selected file and preview from the page.

The generated sample and report live in `examples/`; the independent expected arithmetic is in `examples/expected.json`. This text walkthrough is sufficient for a reviewer without any screenshots or video. If capturing media later, use only this fictional sample in a clean browser view and inspect visible content and metadata before publication.
