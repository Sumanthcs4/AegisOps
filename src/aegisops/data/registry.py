#Registry = Which incident are we investigating?


from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class IncidentCase:
    """Agent-safe representation of an incident case."""

    case_id: str


class CaseRegistry:
    """Discovers RE2 cases and assigns neutral identifiers."""

    def __init__(self, dataset_path: Path):
        self.dataset_path = Path(dataset_path)
        self._cases: dict[str, Path] = {}
        self._discover_cases()

    def _discover_cases(self) -> None:
        """Discover RE2 case directories and assign neutral IDs."""

        if not self.dataset_path.exists():
            raise FileNotFoundError(
                f"Dataset directory does not exist: {self.dataset_path}"
            )

        case_directories = sorted(
            path
            for path in self.dataset_path.iterdir()
            if path.is_dir() and path.name.lower().startswith("re2")
        )

        if not case_directories:
            raise ValueError("No RE2 case directories found.")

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
        """
        Internal method for trusted application components.

        Never expose this method directly as an agent tool.
        """

        if case_id not in self._cases:
            raise KeyError(f"Unknown incident case: {case_id}")

        return self._cases[case_id]

    def total_cases(self) -> int:
        return len(self._cases)
