# Test it on a Mac

This guide starts with a downloaded copy of the project. You only need Python 3.12 or newer and a browser. The quick start uses the existing interface directly, so there is no Node.js/npm setup, frontend build, AI account, or API key to configure.

**Only use fictional data. The supplied sample records and calculation rules are all invented.**

## 1. Download the project

On the GitHub repository page, click the green **Code** button, then **Download ZIP**. Double-click the downloaded ZIP in Finder to unzip it.

Open the resulting folder. You should see `README.md`, `requirements.txt`, `scripts`, and `reporting_demo`. Use this folder for the next step. Its name might end in `-main`; that is normal.

## 2. Open Terminal in that folder

Press **Command + Space**, type **Terminal** (终端), and press Return.

Type `cd` followed by **one space**, then drag the project folder from Finder into the Terminal window. Press Return. Dragging inserts the path correctly even when a folder name contains spaces. Do not drag the ZIP file or README file; drag the unzipped folder containing them.

## 3. Start the app

Copy this command into Terminal and press Return:

```sh
bash scripts/start_mac.sh
```

The first run creates a `.venv` environment in the project folder and installs the packages listed in `requirements.txt`. It does not install packages into your system Python. The package download needs an internet connection; the calculations themselves run locally.

When you see **Open http://127.0.0.1:5050**, leave Terminal running and open that address in Safari or Chrome. The development-server notice is normal for this local demo.

If the launcher says Python is missing or too old, download a stable Python 3.12-or-newer macOS installer from [python.org](https://www.python.org/downloads/macos/). Install it, reopen Terminal, return to the project folder as above, and rerun the command.

## 4. Try the sample without uploading anything

Click **Use fictional sample**. The expected summary is:

| Result | Expected value |
| --- | ---: |
| Revenue | 26,300.00 DCU |
| Profit | 6,000.00 DCU |
| Overall margin | 22.81% |
| Fictional commission | 256.00 DCU |

You should see four orders and one warning: **DEMO-004: Margin is N/A because revenue is zero.** The loss on DEMO-003 is valid.

Click **Customers** to see three customer groups, then **Staff** to see two staff groups. Click **Download report**. A file called `fictional-calculation-results.xlsx` should download through your browser. If you have Excel or Numbers, open it and look at the Notes, Summary, and Warnings sheets. The on-screen preview is enough to check the results if you do not have a spreadsheet app.

## 5. Test an upload

1. Click **Download sample workbook**. This downloads `fictional-calculation-orders.xlsx`.
2. In the upload area, choose that downloaded file using the file picker.
3. Click **Validate & preview**. The summary should match the table above.
4. Click **Download report** to test exporting an uploaded workbook.
5. To see an error, download the separate **invalid fictional sample** and upload it. Validation should report missing revenue in row 2. That sample is deliberately incomplete; do not use real business files for this test.

## 6. Stop and restart

To stop the app, return to Terminal and press **Control + C** (not Command + C). The local page will stop responding to new requests once the server is stopped.

Next time, open Terminal in the same project folder and run:

```sh
bash scripts/start_mac.sh
```

Your Python environment is reused. This app does not retain previous uploads or reports on the server. Files you downloaded through the browser remain wherever you saved them.

## Common problems

| What you see | What to do |
| --- | --- |
| `No such file or directory: scripts/start_mac.sh` | Terminal is in the wrong folder. Repeat step 2 using the folder that contains README.md and scripts. |
| Python is missing or too old | Install Python 3.12 or newer from the official link above, reopen Terminal, and retry. |
| Package installation fails | Check your internet connection and read the final pip error. The launcher stops rather than starting with missing dependencies. Rerunning the same command retries installation. |
| `Address already in use` | Run `bash scripts/start_mac.sh 5051` and open **http://127.0.0.1:5051**. You can choose another free port the same way. |
| The browser cannot connect | Check that Terminal is still running the app and use the exact address/port it prints. A server started with the manual Python command defaults to port 5000. |
| The existing `.venv` uses older Python | Rename `.venv` to `.venv-old` in Finder, then rerun the launcher. Finder's **Command + Shift + .** shortcut shows hidden items. |

For development tools and frontend checks, use the separate developer setup in [README](../README.md). They are optional for trying the app.
