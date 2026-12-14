import csv
import json
import os
import urllib.request
from pathlib import Path
from typing import TypeAlias, cast

JSONValue: TypeAlias = (
    str | int | float | bool | None | list["JSONValue"] | dict[str, "JSONValue"]
)
Model: TypeAlias = dict[str, JSONValue]

BASE_URL = "https://artificialanalysis.ai/api/v2/language/models/free"


def get_api_key() -> str | None:
    api_key = os.environ.get("AA_API_KEY")
    if api_key:
        return api_key

    env_file = Path(".env")
    if not env_file.is_file():
        return None

    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        if separator and key.strip() == "AA_API_KEY":
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            return value or None

    return None


def fetch_models(api_key: str) -> list[Model]:
    all_models: list[Model] = []
    page = 1

    while True:
        request = urllib.request.Request(
            f"{BASE_URL}?page={page}",
            headers={"x-api-key": api_key, "User-Agent": "Mozilla/5.0"},
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            payload: object = json.loads(response.read().decode("utf-8"))

        if not isinstance(payload, dict):
            raise ValueError(f"Unexpected response on page {page}: expected an object")

        data = payload.get("data")
        if not isinstance(data, list):
            raise ValueError(f"Unexpected response on page {page}: missing model list")
        if not data:
            break
        if any(
            not isinstance(model, dict)
            or not all(isinstance(key, str) for key in model)
            for model in data
        ):
            raise ValueError(f"Unexpected model data on page {page}")

        all_models.extend(cast(list[Model], data))

        pagination = payload.get("pagination")
        if isinstance(pagination, dict):
            total_pages = pagination.get("total_pages") or pagination.get("pages")
            if isinstance(total_pages, int) and page >= total_pages:
                break
        page += 1

    return all_models


def is_empty(value: JSONValue) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (dict, list)):
        return not value
    return False


def trim_empty_values(value: JSONValue) -> JSONValue:
    if isinstance(value, dict):
        trimmed: dict[str, JSONValue] = {}
        for key, item in value.items():
            item = trim_empty_values(item)
            if not is_empty(item):
                trimmed[key] = item
        return trimmed
    if isinstance(value, list):
        trimmed_list = [trim_empty_values(item) for item in value]
        return [item for item in trimmed_list if not is_empty(item)]
    return value


def write_outputs(models: list[Model]) -> None:
    with open("aa_models_raw.json", "w", encoding="utf-8") as file:
        json.dump(models, file, indent=2, ensure_ascii=False)

    trimmed_models = [trim_empty_values(model) for model in models]
    with open("aa_models_trimmed.json", "w", encoding="utf-8") as file:
        json.dump(trimmed_models, file, indent=2, ensure_ascii=False)

    with open("aa_models_table.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                "Model",
                "Reasoning Depth",
                "Artificial Analysis Intelligence Index",
                "Cost per Task (USD)",
            ]
        )

        for model in models:
            effort = model.get("effort")
            if isinstance(effort, dict):
                depth = effort.get("label") or effort.get("slug") or ""
            elif model.get("is_reasoning") or model.get("isReasoning"):
                depth = "Reasoning"
            else:
                depth = "Non-reasoning"

            evaluations = model.get("evaluations")
            index_score = None
            if isinstance(evaluations, dict):
                index_score = evaluations.get(
                    "artificial_analysis_intelligence_index"
                )
            index_score = (
                index_score
                or model.get("intelligenceIndex")
                or model.get("intelligence_index")
            )

            cost = (
                model.get("artificial_analysis_intelligence_index_cost")
                or model.get("intelligenceIndexCostPerTask")
                or {}
            )
            cost_per_task = None
            if isinstance(cost, dict):
                cost_per_task = cost.get("cost_per_task")
                if cost_per_task is None:
                    cost_per_task = cost.get("total")

            writer.writerow(
                [model.get("name", ""), depth, index_score, cost_per_task]
            )


def main() -> None:
    api_key = get_api_key()
    if not api_key:
        raise SystemExit(
            "Set AA_API_KEY in .env or as an environment variable before running."
        )

    models = fetch_models(api_key)
    print(f"Fetched {len(models)} models.")
    write_outputs(models)
    print("Saved aa_models_raw.json, aa_models_trimmed.json, and aa_models_table.csv")


if __name__ == "__main__":
    main()
