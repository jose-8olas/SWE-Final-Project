# Low-Stock Detection Pipeline

A Python prototype for retail inventory. It reads an inventory CSV, flags items that will run out within 7 days, suggests a reorder quantity, and lets the Store Manager approve, reject, or modify each suggestion. It never places orders.

Course project for CEN 5035 / CEN 4010, Florida Atlantic University. Author: Jose Olascoaga.

- Report: the Solution Design Report PDF is in this repository (`docs/`) and was submitted with the project.
- Repository: https://github.com/jose-8olas/SWE-Final-Project
- Demo video: https://youtu.be/oVgbgXcNKC0 (or click below). I cleared my previous test runs for simplicity, as I had many.

[![Demo video](https://img.youtube.com/vi/oVgbgXcNKC0/0.jpg)](https://youtu.be/oVgbgXcNKC0)

## How it works

1. **Login:** Store Manager or Inventory Employee (demo accounts).
2. **Load CSV:** bad rows are reported as "insufficient data", never guessed.
3. **Rules Engine:** days of stock = stock ÷ average daily sales. Flag at 7 days or fewer. Reorder enough for about 14 days.
4. **AI explanation:** OpenAI explains each flagged item using only the calculated facts. Every answer is checked. If the AI fails or its text is rejected, a template is used.
5. **Manager review:** approve, reject, or modify (a reason is required for this part). Every decision goes in a review log.

The AI never changes a number. Supplier cost is never sent to the AI and is hidden from the employee role.

## DEMO GIFS

Employee Account and Supabase

![Employee review demo](docs/gif_swe1.gif)

Manager Account

![Employee review demo](docs/gif_swe2.gif)

Manager Account on Supabase

![Employee review demo](docs/gif_swe3.gif)

## Architecture

The pipeline consists of three main parts. Firstly, it has a Rules Engine component. This consists of calculations that will be used for the recommendations. Next, we have the AI part. This consists of creating the AI explanation for each item. Lastly, the final component involves the store manager reviewing the recommendations. For example, he or she can approve, modify, or reject them.

![Architecture diagram](docs/figure-5-1-architecture.png)

## Run it (step by step)

You need Python 3.10+ and Git. Commands are for Windows PowerShell (on macOS/Linux use `python3` and `source .venv/bin/activate`).

**1. Get the code**

```powershell
git clone https://github.com/jose-8olas/SWE-Final-Project.git
cd SWE-Final-Project
```

**2. Create the environment and install**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**3. Add your settings**

Copy `.env.example` to your `.env`:

```powershell
copy .env.example .env
```

Open `.env` and set your OpenAI key. Never commit `.env`. Double check you added files to `.gitignore` that you do not want committed.

```
OPENAI_API_KEY=your-key-here
OPENAI_MODEL=gpt-4.1-mini
```

No key? Skip this. The program still runs and uses the template for every explanation.

**4. Run the demo file**

```powershell
python main.py data\demo_inventory.csv
```

Log in with a demo account (below). Expected result: 13 items, 2 invalid rows, 5 low-stock items, 1 manager-review item, 6 recommendations.

**5. Review (manager only)**
When asked "Start the Store Manager review now?", type `y`. Then `a` approves, `r` rejects, `m` modifies (new quantity and reason), `s` skips, `q` quits. The review log and access log print at the end.

**6. Try employee login**

- Log in as `employee`: supplier cost is hidden and review is denied.
- Remove the `OPENAI_API_KEY` line and run again: every explanation uses the template.
- `python main.py` with no file uses the larger `data\synthetic_inventory_100.csv`.

### Demo accounts (prototype only)

| Role               | Username   | Password      | Can do                                    |
| ------------------ | ---------- | ------------- | ----------------------------------------- |
| Store Manager      | `manager`  | `manager123`  | Upload, view, supplier cost, review       |
| Inventory Employee | `employee` | `employee123` | Upload and view (no supplier cost/review) |

These are fixed in the code, so they are not safe to use for real scenarios. This is for demonstration purposes.

## Run the tests

```powershell
python -m pytest
```

The tests use a fake AI, so they need no API key or internet.

## Your own CSV

| Column           | Required | Meaning                              |
| ---------------- | -------- | ------------------------------------ |
| `item_name`      | Yes      | Product name                         |
| `current_stock`  | Yes      | Units in stock (0 or more)           |
| `units_sold_30d` | Yes      | Units sold in the last 30 days       |
| `profit_margin`  | No       | Recorded only; does not change flags |
| `supplier_cost`  | No       | Confidential; manager only           |

`python generate_data.py` rebuilds the 100-item dataset. Use fictional data only. This file can be modified to create different 100-item dataset.

## Optional: save results to Supabase

Off by default. To turn it on, create a Supabase project, run `schema.sql` once in its SQL Editor, and add these to `.env` using the **anon** key (never the service-role key):

```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
```

The program then prints `Saving to Supabase: ON`. Supplier cost is never saved. The database rules are prototype-only: anyone holding the key can read and write the tables, and roles are enforced by the program, not the database.

Note: You do not need to `pip install supabase` since it is in the requirements.txt

## Files

`main.py` (runs the flow), `csv_handler.py` (read and validate), `rules_engine.py` (calculations), `justification.py` and `llm_client.py` (AI, check, template), `recommendation.py`, `review.py` and `review_cli.py` (manager review), `access.py` (login and roles), `storage.py` and `schema.sql` (optional Supabase), `generate_data.py` (generates 100-item dataset), `tests/`, `data/`.

## Known limitations

- Without Supabase, data is lost when the program closes.
- Fixed demo accounts; Supabase tables use prototype access rules.
- Tested only on synthetic data, not with a real store or Store Manager.
- The 7-day and 14-day values are fixed; supplier delivery times are not modeled.
- AI text can have small wording glitches, and the template writes "1 units" for one unit.
- Not tested whether the AI text is clearer than the template for real users.

## AI assistance

AI was used to develop the README instructions. AI gave me the initial draft baased on my report and code files. I modified the README and then asked AI to adjust my wording and improve clarity. I used Claude to help write and test the code and draft parts of the report. I ran and reviewed everything myself. What I changed or rejected is in the report.

## Validation evidence

Terminal output and Supabase screenshots from the runs are in [`docs/validation-evidence.md`](docs/validation-evidence.md). The 100-item timing run uses `python time_run.py data\synthetic_inventory_100.csv`, which times the pipeline without login or Supabase saving.

## License and contributing

MIT License (see [`LICENSE`](LICENSE)). This is a course project, so it is not set up for outside contributions, but see [`CONTRIBUTING.md`](CONTRIBUTING.md) for how to report a problem or run the tests.
