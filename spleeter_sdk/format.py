from typing import Literal
from pathlib import Path
import subprocess
import logging

logger = logging.getLogger(__name__)
T_Quality = Literal[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
DEFAULT_QUALITY = 0
FFMPEG = "ffmpeg"


def convert_audio_to_mp3(
    *,
    path_in: Path,
    quality: T_Quality = DEFAULT_QUALITY,
    delete_old: bool = True,
    verbose: Literal["quiet", "panic", "fatal", "error", "warning", "info", "verbose", "debug", "trace"] = "warning"
) -> Path:
    """Convierte audio a mp3 usando ffmpeg."""
    if not path_in.exists():
        raise ValueError(f"The file {path_in} does not exist.")
    
    path_out = path_in.with_suffix(".mp3")

    subprocess.run(
        [FFMPEG, "-v", verbose, "-i", str(path_in), "-q:a", str(quality), str(path_out)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT if verbose == "quiet" else None,
    )

    _log = f"Audio converted - path_in={path_in} - path_out={path_out} - quality={quality}"
    if delete_old:
        path_in.unlink()
        logger.info(f"{_log} ** `path_in` [DELETED].")
    else:
        logger.info(_log)
    return path_out
