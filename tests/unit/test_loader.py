

import pandas as pd
import pytest

from aegisops.data.registry import CaseRegistry
from aegisops.data.loader import TelemetryLoader


def create_case(tmp_path, name, include_logs=True, include_traces=True):
    case_path = tmp_path / name
    case_path.mkdir()

    pd.DataFrame({
        "time": [1700000000, 1700000001],
        "frontend_cpu": [0.5, 0.7],
    }).to_parquet(case_path / "metrics.parquet")

    if include_logs:
        pd.DataFrame({
            "timestamp": [1700000000],
            "container_name": ["frontend"],
            "message": ["request received"],
        }).to_parquet(case_path / "logs.parquet")

    if include_traces:
        pd.DataFrame({
            "traceID": ["trace_1"],
            "spanID": ["span_1"],
            "duration": [100],
        }).to_parquet(case_path / "traces.parquet")

    return case_path


def test_loads_all_telemetry(tmp_path):
    create_case(tmp_path, "re2ob_case")

    registry = CaseRegistry(tmp_path)
    loader = TelemetryLoader(registry)

    incident = loader.load_case("case_0001")

    assert isinstance(incident.metrics, pd.DataFrame)
    assert isinstance(incident.logs, pd.DataFrame)
    assert isinstance(incident.traces, pd.DataFrame)

    assert len(incident.metrics) == 2
    assert len(incident.logs) == 1
    assert len(incident.traces) == 1


def test_handles_missing_logs(tmp_path):
    create_case(
        tmp_path,
        "re2tt_case",
        include_logs=False,
    )

    registry = CaseRegistry(tmp_path)
    loader = TelemetryLoader(registry)

    incident = loader.load_case("case_0001")

    assert incident.logs is None
    assert incident.quality_report["missing_logs"] is True


def test_handles_missing_traces(tmp_path):
    create_case(
        tmp_path,
        "re2ss_case",
        include_traces=False,
    )

    registry = CaseRegistry(tmp_path)
    loader = TelemetryLoader(registry)

    incident = loader.load_case("case_0001")

    assert incident.traces is None
    assert incident.quality_report["missing_traces"] is True


def test_missing_metrics_raises_error(tmp_path):
    case_path = tmp_path / "re2ob_case"
    case_path.mkdir()

    registry = CaseRegistry(tmp_path)
    loader = TelemetryLoader(registry)

    with pytest.raises(FileNotFoundError):
        loader.load_case("case_0001")


def test_unknown_case_raises_error(tmp_path):
    create_case(tmp_path, "re2ob_case")

    registry = CaseRegistry(tmp_path)
    loader = TelemetryLoader(registry)

    with pytest.raises(KeyError):
        loader.load_case("case_9999")
