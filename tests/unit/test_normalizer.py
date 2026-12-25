
import pandas as pd

from aegisops.data.loader import IncidentData
from aegisops.data.normalizer import TelemetryNormalizer
from aegisops.data.registry import CaseRegistry


def test_normalization_preserves_raw_data():
    registry = CaseRegistry()
    from aegisops.data.loader import TelemetryLoader

    incident = TelemetryLoader(registry).load_case("case_0001")

    original_metrics = incident.metrics.copy(deep=True)
    original_logs = incident.logs.copy(deep=True)
    original_traces = incident.traces.copy(deep=True)

    normalized = TelemetryNormalizer().normalize(incident)

    assert incident.metrics.equals(original_metrics)
    assert incident.logs.equals(original_logs)
    assert incident.traces.equals(original_traces)

    assert "timestamp_utc" in normalized.metrics.columns
    assert "timestamp_utc" in normalized.logs.columns
    assert "start_timestamp_utc" in normalized.traces.columns


def test_metrics_timestamp_is_utc():
    registry = CaseRegistry()
    from aegisops.data.loader import TelemetryLoader

    incident = TelemetryLoader(registry).load_case("case_0001")
    normalized = TelemetryNormalizer().normalize(incident)

    assert str(normalized.metrics["timestamp_utc"].dtype) == (
        "datetime64[ns, UTC]"
    )


def test_trace_duration_is_normalized_to_milliseconds_and_preserved():
    traces = pd.DataFrame({
        "startTime": [1705353846065999, 1705353846065431],
        "startTimeMillis": [1705353846065, 1705353846065],
        "duration": [1522, 500],
    })
    incident = IncidentData(
        case_id="case_test",
        metrics=pd.DataFrame({"time": [1705353846]}),
        logs=None,
        traces=traces,
        quality_report={},
    )

    normalized = TelemetryNormalizer().normalize(incident)

    assert normalized.traces["duration"].tolist() == [1522, 500]
    assert normalized.traces["duration_ms"].tolist() == [1.522, 0.5]
    assert incident.traces.equals(traces)


def test_normalizer_handles_missing_optional_telemetry():
    incident = IncidentData(
        case_id="case_test",
        metrics=__import__("pandas").DataFrame({
            "time": [1705353846]
        }),
        logs=None,
        traces=None,
        quality_report={},
    )

    normalized = TelemetryNormalizer().normalize(incident)

    assert normalized.logs is None
    assert normalized.traces is None
