
from aegisops.data.registry import CaseRegistry


def test_discovers_only_re2_cases(tmp_path):
    for name in [
        "re1ob_case",
        "re2ob_case",
        "re2ss_case",
        "re3ob_case",
    ]:
        (tmp_path / name).mkdir()

    registry = CaseRegistry(tmp_path)

    assert registry.total_cases() == 2


def test_generates_neutral_ids(tmp_path):
    (tmp_path / "re2ob_case").mkdir()
    (tmp_path / "re2ss_case").mkdir()

    registry = CaseRegistry(tmp_path)

    cases = registry.list_cases()

    assert [case.case_id for case in cases] == [
        "case_0001",
        "case_0002",
    ]


def test_original_names_not_exposed(tmp_path):
    (tmp_path / "re2ob_currencyservice_cpu_1").mkdir()

    registry = CaseRegistry(tmp_path)

    assert "currencyservice" not in str(registry.list_cases())


def test_unknown_case_raises_error(tmp_path):
    (tmp_path / "re2ob_case").mkdir()

    registry = CaseRegistry(tmp_path)

    try:
        registry.get_case_path("case_9999")
        assert False, "Expected KeyError"
    except KeyError:
        pass



def test_discovers_configured_suite(tmp_path):
    for name in [
        "re2ob_case",
        "re3ob_case",
        "re3ss_case",
    ]:
        (tmp_path / name).mkdir()

    registry = CaseRegistry(
        dataset_path=tmp_path,
        active_suite="RE3",
    )

    assert registry.total_cases() == 2


def test_rejects_invalid_suite(tmp_path):
    try:
        CaseRegistry(
            dataset_path=tmp_path,
            active_suite="RE4",
        )
        assert False, "Expected ValueError"
    except ValueError:
        pass
