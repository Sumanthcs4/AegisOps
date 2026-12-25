#given a neutral incident ID, load its raw metrics, logs and traces without modifying the original data

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from aegisops.data.registry import CaseRegistry


@dataclass
class IncidentData:
    """Raw telemetry for a single incident."""

    case_id: str
    metrics: pd.DataFrame
    logs: pd.DataFrame | None
    traces: pd.DataFrame | None
    quality_report: dict


class TelemetryLoader:
    """Loads raw telemetry for individual incident cases."""

    def __init__(self, registry: CaseRegistry):
        self.registry = registry

    def load_case(self, case_id: str) -> IncidentData:
        """Load metrics, logs and traces for one incident."""

        case_path = self.registry.get_case_path(case_id)

        metrics = self._read_parquet(case_path / "metrics.parquet", required=True)
        logs = self._read_parquet(case_path / "logs.parquet")
        traces = self._read_parquet(case_path / "traces.parquet")

        quality_report = {
            "missing_logs": logs is None,
            "missing_traces": traces is None,
            "metrics_rows": len(metrics),
            "log_rows": len(logs) if logs is not None else 0,
            "trace_rows": len(traces) if traces is not None else 0,
            "metrics_null_cells": int(metrics.isna().sum().sum()),
            "log_null_cells": (
                int(logs.isna().sum().sum()) if logs is not None else None
            ),
            "trace_null_cells": (
                int(traces.isna().sum().sum()) if traces is not None else None
            ),
        }

        return IncidentData(
            case_id=case_id,
            metrics=metrics,
            logs=logs,
            traces=traces,
            quality_report=quality_report,
        )

    @staticmethod
    def _read_parquet(
        file_path: Path,
        required: bool = False,
    ) -> pd.DataFrame | None:
        """Read a Parquet file without modifying its contents."""

        if not file_path.exists():
            if required:
                raise FileNotFoundError(
                    f"Required telemetry file is missing: {file_path.name}"
                )
            return None

        return pd.read_parquet(file_path)
