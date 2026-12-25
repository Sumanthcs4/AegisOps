from pathlib import Path
from collections import Counter

import pandas as pd

from aegisops.data.registry import CaseRegistry

DATASET_PATH = Path("data/raw/rcaeval")

registry = CaseRegistry(DATASET_PATH)

metric_case_counts = Counter()
metric_null_counts = Counter()
metric_dtypes = {}
row_counts = []
sampling_intervals = []
missing_time_cases = []

for case in registry.list_cases():
    case_path = registry.get_case_path(case.case_id)
    metrics_path = case_path / "metrics.parquet"

    df = pd.read_parquet(metrics_path)

    row_counts.append(len(df))

    if "time" not in df.columns:
        missing_time_cases.append(case.case_id)
    else:
        timestamps = pd.to_numeric(df["time"], errors="coerce").dropna()
        differences = timestamps.sort_values().diff().dropna()

        if not differences.empty:
            sampling_intervals.extend(differences.tolist())

    for column in df.columns:
        if column == "time":
            continue

        metric_case_counts[column] += 1
        metric_null_counts[column] += int(df[column].isna().sum())
        metric_dtypes.setdefault(column, set()).add(str(df[column].dtype))

print("\n========== METRICS INVENTORY ==========")
print("Total RE2 cases:", registry.total_cases())
print("Unique metric columns:", len(metric_case_counts))
print("Total metric columns across cases:", sum(metric_case_counts.values()))

print("\n========== METRIC COLUMNS ==========")

for column in sorted(metric_case_counts):
    dtypes = ", ".join(sorted(metric_dtypes[column]))
    print(
        f"{column:55} "
        f"Cases: {metric_case_counts[column]:3} "
        f"Nulls: {metric_null_counts[column]:8} "
        f"Types: {dtypes}"
    )

print("\n========== METRICS ROW COUNTS ==========")
print("Minimum rows:", min(row_counts))
print("Maximum rows:", max(row_counts))
print("Average rows:", round(sum(row_counts) / len(row_counts), 2))

print("\n========== SAMPLING INTERVALS ==========")

if sampling_intervals:
    intervals = pd.Series(sampling_intervals)
    print("Minimum interval:", intervals.min(), "seconds")
    print("Median interval:", intervals.median(), "seconds")
    print("Maximum interval:", intervals.max(), "seconds")

print("\nCases without time column:", missing_time_cases)
print("\n========== INVENTORY COMPLETE ==========")
