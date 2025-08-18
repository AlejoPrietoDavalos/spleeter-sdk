from typing import Literal, get_args
from pathlib import Path

T_Stems = Literal[2, 4, 5]
ALLOWED_STEMS = get_args(T_Stems)
DEFAULT_STEMS = 5

path_output_stems = Path("output_stems")
path_output_stems.mkdir(parents=True, exist_ok=True)
