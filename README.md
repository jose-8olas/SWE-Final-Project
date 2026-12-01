# Low-Stock Detection Pipeline

A small Python prototype for retail inventory. **Rules calculate, AI explains, a human approves.**

It reads an inventory CSV, finds items that will run out soon, suggests how much to reorder, and has the Store Manager approve, reject, or modify each suggestion. It never places orders.

Course project for CEN 5035 / CEN 4010 (Florida Atlantic University). Author: Jose Olascoaga.

- Solution Design Report: see the PDF submitted with the project. The Report is also available in my github repo
- Demo recording: _(add link)_

## Why this exists

Stores often check stock by hand, so a fast-selling item can run out between checks. A fixed "fewer than N units" alert also misses the point: 10 units of a slow seller is fine, while 10 units of a fast seller is not. This prototype looks at **days of stock left** (stock divided by average daily sales) instead of a fixed number.

## How it works

1. **Login.** Two demo roles: Store Manager and Inventory Employee.
2. **Load the CSV.** Rows with missing or invalid data are kept and marked "insufficient data". Nothing is guessed.
3. **Rules Engine.** Calculates average daily sales, days of stock left, the low-stock flag (7 days or fewer), and the reorder quantity (enough for about 14 days).
4. **AI explanation.** For each flagged item, OpenAI writes a 2–5 sentence explanation using only the calculated facts. Supplier cost is never sent. Every answer is checked. If the call fails, is too slow, or the check fails, a fixed template is used instead.
5. **Manager review.** The Store Manager approves, rejects, or modifies each recommendation. A modification needs a reason and a new quantity. Every decision goes into a review log.

The AI never changes a number. The numbers always come from the rules.

```
CSV -> validation -> Rules Engine -> AI explanation (or template) -> recommendation -> Store Manager review -> review log
          login and access log control who can do what
```

## Prerequisites

- Python 3.10 or newer
- Git
- An OpenAI API key (optional: without one, the program still runs and uses the template for every explanation)

## Setup

These commands are for Windows PowerShell. On macOS or Linux, use `python3` and `source .venv/bin/activate`.

```powershell
git clone https://github.com/YOUR-USERNAME/low-stock-detection-pipeline.git
cd low-stock-detection-pipeline

python -m venv .venv
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### Configuration

Copy the example file and add your key:

```powershell
copy .env.example .env
```

Edit `.env`:

```
OPENAI_API_KEY=your-key-here
OPENAI_MODEL=gpt-4.1-mini
```

**Never commit `.env` or share your key.** `.env` is listed in `.gitignore`.

## Run

Run these from the folder that contains `main.py`.

```powershell
python main.py                          # uses data/synthetic_inventory_100.csv
python main.py path\to\your_file.csv    # uses your own file
```

### Demo accounts (prototype only)

| Role               | Username   | Password      | Can do                                                     |
| ------------------ | ---------- | ------------- | ---------------------------------------------------------- |
| Store Manager      | `manager`  | `manager123`  | Upload, view, see supplier cost, approve / reject / modify |
| Inventory Employee | `employee` | `employee123` | Upload and view (no supplier cost, no review)              |

These accounts are fixed in the code for the demo. They are **not secure** and must not be used for real data. Real accounts are future work.

### A quick demo

1. Run `python main.py` and log in as `manager`.
2. Look at the flagged items and their explanations. Each one shows whether the text came from the `AI` or the `TEMPLATE`.
3. In the review menu, approve one item, reject one, and modify one with a reason.
4. At the end, read the review log and the access log.
5. Run again as `employee` to see that review and supplier cost are denied.
6. Run again with the `OPENAI_API_KEY` line removed from `.env` to see the template fallback.

## Sample data

`data/synthetic_inventory_100.csv` is fictional data made for testing. To make a new file:

```powershell
python generate_data.py
```

To use your own file, it needs these columns:

| Column           | Required | Meaning                           |
| ---------------- | -------- | --------------------------------- |
| `item_name`      | Yes      | Product name                      |
| `current_stock`  | Yes      | Units in stock (0 or more)        |
| `units_sold_30d` | Yes      | Units sold in the last 30 days    |
| `profit_margin`  | No       | Shown only; does not change flags |
| `supplier_cost`  | No       | Confidential; Store Manager only  |

Do not put real or personal business data in this repository.

## Run the tests

```powershell
python -m pytest
python -m pytest -v        # one line per test
```

The tests use a fake AI function, so they need no API key and no internet.

## Project layout

| File                | What it does                                                |
| ------------------- | ----------------------------------------------------------- |
| `main.py`           | Runs the whole flow                                         |
| `csv_handler.py`    | Reads and validates the CSV                                 |
| `rules_engine.py`   | Days of stock, low-stock flag, reorder quantity             |
| `justification.py`  | AI request, answer check, template fallback, parallel calls |
| `llm_client.py`     | Connects to OpenAI                                          |
| `recommendation.py` | Builds a recommendation with its source file and row        |
| `review.py`         | Approve, reject, modify, and the review log                 |
| `review_cli.py`     | The manager's review menu                                   |
| `access.py`         | Login, roles, permission checks, access log                 |
| `generate_data.py`  | Makes synthetic test data                                   |
| `tests/`            | Automated tests                                             |
| `data/`             | Sample CSV files                                            |

## Known limitations

- Data is kept in memory only and is lost when the program closes.
- Demo accounts and passwords are fixed in the code.
- Everything was tested with synthetic data. It has not been tested with a real store or a real Store Manager.
- The 7-day and 14-day values are fixed. Supplier delivery times are not modeled.
- AI explanations sometimes have small wording problems, and the template writes "1 units" for one unit.
- Results are only as current as the uploaded CSV.
- Whether the AI text is clearer than the template for real users has not been tested.

## AI assistance

I used Claude to help write and test the code and to draft parts of the report. I reviewed and ran everything myself, and I list what I changed or rejected in the report (Sections 8.4 and the Notes on AI Assistance).

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md) and [LICENSE](LICENSE).
