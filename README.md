# Artificial Analysis Free Models Export

Fetches all pages of the Artificial Analysis free language models API and exports the response as raw JSON and a summary CSV.

## Requirements

- Python 3.10 or later
- An Artificial Analysis API key with access to `GET /api/v2/language/models/free`

The script uses only the Python standard library.

## Run

Create a `.env` file in the repository root and set your key:

```text
AA_API_KEY=your_api_key
```

Keep the key local: `.env` is ignored by Git. An `AA_API_KEY` environment variable takes precedence over the value in `.env`.

On Windows PowerShell, create a virtual environment and run the exporter:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe fetch_aa.py
```

The script requests pages until the API's reported final page or an empty data page. It writes:

- `aa_models_raw.json` — the complete model objects returned by the API
- `aa_models_trimmed.json` — the same models with null, blank, and empty values removed recursively
- `aa_models_table.csv` — model name, reasoning depth, Artificial Analysis Intelligence Index, and cost per task

Some API tiers may not return cost-per-task details; in that case, the CSV field is blank.
The trimmed JSON keeps populated API fields, including meaningful `0` and `false` values; the raw JSON remains unchanged.

## Validation

There is no configured build or lint command. Run the tests and syntax check with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover
.\.venv\Scripts\python.exe -m py_compile fetch_aa.py
```

To run only the trimmed-export test:

```powershell
.\.venv\Scripts\python.exe -m unittest test_fetch_aa.WriteOutputsTests.test_writes_trimmed_json_and_preserves_raw_export
```
