
from dataclasses import dataclass

import pandas as pd

from aegisops.data.loader import IncidentData


@dataclass
class NormalizedIncidentData:
    """Normalized telemetry for one incident."""

    case_id: str
    metrics: pd.DataFrame
    logs: pd.DataFrame | None
    traces: pd.DataFrame | None


class TelemetryNormalizer:
    """Normalize telemetry timestamps without modifying raw data."""

    def normalize(self, incident: IncidentData) -> NormalizedIncidentData:
        metrics = self._normalize_metrics(incident.metrics)
        logs = self._normalize_logs(incident.logs)
        traces = self._normalize_traces(incident.traces)

        return NormalizedIncidentData(
            case_id=incident.case_id,
            metrics=metrics,
            logs=logs,
            traces=traces,
        )

    @staticmethod
    def _normalize_metrics(metrics: pd.DataFrame) -> pd.DataFrame:
        normalized = metrics.copy()

        normalized["timestamp_utc"] = pd.to_datetime(
            normalized["time"],
            unit="s",
            utc=True,
            errors="coerce",
        )

        return normalized

    @staticmethod
    def _normalize_logs(
        logs: pd.DataFrame | None,
    ) -> pd.DataFrame | None:
        if logs is None:
            return None

        normalized = logs.copy()

        normalized["timestamp_utc"] = pd.to_datetime(
            normalized["timestamp"],
            unit="s",
            utc=True,
            errors="coerce",
        )

        return normalized

    @staticmethod
    def _normalize_traces(
        traces: pd.DataFrame | None,
    ) -> pd.DataFrame | None:
        if traces is None:
            return None

        normalized = traces.copy()

        normalized["start_timestamp_utc"] = pd.to_datetime(
            normalized["startTime"],
            unit="us",
            utc=True,
            errors="coerce",
        )

        normalized["start_timestamp_millis_utc"] = pd.to_datetime(
            normalized["startTimeMillis"],
            unit="ms",
            utc=True,
            errors="coerce",
        )

        # RCAEval stores trace durations in microseconds.
        normalized["duration_ms"] = normalized["duration"] / 1000

        return normalized
