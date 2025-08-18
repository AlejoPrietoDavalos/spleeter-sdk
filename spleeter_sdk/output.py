from typing import Literal, Optional
from pathlib import Path

from pydantic import BaseModel


class SpleeterOutput(BaseModel):
    status: Literal["ok"]
    path_output: Path
    path_other: Optional[Path]
    path_drums: Optional[Path]
    path_bass: Optional[Path]
    path_piano: Optional[Path]
    path_voice: Optional[Path]
