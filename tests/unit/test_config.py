
from pathlib import Path

from aegisops.config.settings import settings


def test_default_application_settings():
    assert settings.app_name == "AegisOps"
    assert settings.environment == "development"


def test_default_dataset_settings():
    assert settings.data.dataset_root == Path("data/raw/rcaeval")
    assert settings.data.active_suite == "RE2"


def test_dataset_root_is_a_path():
    assert isinstance(settings.data.dataset_root, Path)
