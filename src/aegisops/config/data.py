
from pathlib import Path

from pydantic import BaseModel, Field


class DataSettings(BaseModel):
    """Configuration for RCAEval dataset access."""

    dataset_root: Path = Path("data/raw/rcaeval") 

    active_suite: str = Field( #selects RE2 as our current development dataset. Validation prevents invalid suite names.
        default="RE2",
        pattern=r"^RE[123]$",
    )
