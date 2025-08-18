from pathlib import Path
import subprocess
import logging

from spleeter_sdk.const import ALLOWED_STEMS, T_Stems
from spleeter_sdk.output import SpleeterOutput

logger = logging.getLogger(__name__)


def run_cmd_spleeter(*, path_audio: Path, path_output_stems: Path, stems: T_Stems) -> None:
    """Run spleeter on path_audio, and save in the `path_output_spleeter` folder,
    inside a folder with the name of the audio and the files that spleeter generates.
    
    ### Parameters
    - `path_audio: (Path)` Input audio to separate the stems.
    - `path_output_stems: (Path)` Output folder where spleeter will save the data.

    - TODO: https://github.com/deezer/spleeter/wiki/2.-Getting-started#using-models-up-to-16khz
    """
    if stems not in ALLOWED_STEMS:
        raise ValueError(f"Invalid stem {stems}.")

    logger.info(f"- Run spleeter - path_audio={path_audio} -> path_output_spleeter={path_output_stems}")

    cmd = (
        f"spleeter separate -p spleeter:{stems}stems "
        f"-o {path_output_stems} "
        f"{path_audio}"
    )
    subprocess.run(["bash", "-c", cmd], check=True)


class SpleeterClient:
    def __init__(self, *, path_output_stems: Path):
        self.path_output_stems = path_output_stems

    def run_spleeter(self, *, path_audio: Path, stems: T_Stems):
        run_cmd_spleeter(
            path_audio=path_audio,
            path_output_stems=self.path_output_stems,
            stems=stems
        )
        #return SpleeterOutput(
        #    status="ok",
        #    path_output=
        #)
