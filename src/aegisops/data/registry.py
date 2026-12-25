#Registry = Which incident are we investigating?



from dataclasses import dataclass
from pathlib import Path

from aegisops.config.settings import settings


@dataclass(frozen=True)
class IncidentCase:
    """Agent-safe representation of an incident case."""

    case_id: str


class CaseRegistry:
    """Discovers incident cases and assigns neutral identifiers."""

    def __init__(
        self,
        dataset_path: Path | None = None,
        active_suite: str | None = None,
    ):
        self.dataset_path = Path(
            dataset_path if dataset_path is not None
            else settings.data.dataset_root
        )

        self.active_suite = (
            active_suite
            if active_suite is not None
            else settings.data.active_suite
        )

        if self.active_suite not in {"RE1", "RE2", "RE3"}:
            raise ValueError(f"Unsupported dataset suite: {self.active_suite}")

        self._cases: dict[str, Path] = {}
        self._discover_cases()

    def _discover_cases(self) -> None:
        """Discover cases belonging to the configured suite."""

        if not self.dataset_path.exists():
            raise FileNotFoundError(
                f"Dataset directory does not exist: {self.dataset_path}"
            )

        suite_prefix = self.active_suite.lower()

        case_directories = sorted(
            path
            for path in self.dataset_path.iterdir()
            if path.is_dir()
            and path.name.lower().startswith(suite_prefix)
        )

        if not case_directories:
            raise ValueError(
                f"No {self.active_suite} case directories found."
            )

        self._cases = {
            f"case_{index:04d}": path
            for index, path in enumerate(case_directories, start=1)
        }

    def list_cases(self) -> list[IncidentCase]:
        """Return neutral case IDs without exposing directory names."""

        return [
            IncidentCase(case_id=case_id)
            for case_id in self._cases
        ]

    def get_case_path(self, case_id: str) -> Path:
        """Internal path lookup for trusted application components."""

        if case_id not in self._cases:
            raise KeyError(f"Unknown incident case: {case_id}")

        return self._cases[case_id]

    def total_cases(self) -> int:
        return len(self._cases)
