# Copilot instructions

## Project shape

This repository is a single-file Python CLI with a focused standard-library test. `fetch_aa.py` reads `AA_API_KEY` from the process environment first, then from `.env`, requests the Artificial Analysis free language models endpoint page by page, and transforms the returned model objects into three local exports:

- `aa_models_raw.json` preserves the full API model objects.
- `aa_models_trimmed.json` preserves populated API fields and removes null, blank, and empty nested values.
- `aa_models_table.csv` selects the name, reasoning depth, intelligence index, and cost-per-task fields.

The exporter and tests use only the Python standard library; there are no package, build, or lint configurations in this repository.

## Commands

On Windows, run the exporter, tests, and syntax check with the project virtual environment:

```powershell
.\.venv\Scripts\python.exe fetch_aa.py
.\.venv\Scripts\python.exe -m unittest discover
.\.venv\Scripts\python.exe -m unittest test_fetch_aa.WriteOutputsTests.test_writes_trimmed_json_and_preserves_raw_export
.\.venv\Scripts\python.exe -m py_compile fetch_aa.py
```

## Repository-specific conventions

- Keep pagination intact: the endpoint is paginated, so fetching only page 1 produces an incomplete export. Stop when the API reports the final page or returns an empty `data` list.
- Keep API credentials out of source, generated output, and logs. `.env` is local and Git-ignored; environment-variable configuration takes precedence.
- Preserve the raw JSON export when adjusting CSV field mappings or trimming behavior. The API fields have alternate names/shapes handled in the CSV transformation, and cost-per-task data can be absent at some API tiers.
- Trim recursively only for the trimmed JSON output; retain `0` and `false` values.
- Keep generated exports and the virtual environment local; `.gitignore` excludes them.
- Use the existing standard-library approach unless a concrete requirement justifies changing dependencies.

See [README.md](../README.md) for setup and usage details.
