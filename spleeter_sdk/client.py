import asyncio
import json
from pathlib import Path
from typing import Literal
import subprocess
import logging

from spleeter_sdk.const import ALLOWED_STEMS, T_Stems, path_output_stems
from spleeter_sdk.format import convert_audio_to_mp3

logger = logging.getLogger(__name__)


def write_info(*, path_audio: Path, status: Literal["ok", "processing", "error"]):
    path_info = path_audio.parent / "info.json"
    path_info.write_text(json.dumps({"status": status}), encoding="utf-8")


def run_cmd_spleeter(path_audio: Path, path_output_stems: Path, stems: T_Stems) -> None:
    if stems not in ALLOWED_STEMS:
        raise ValueError(f"Invalid stem {stems}.")
    logger.info(f"[*] Run spleeter CMD: path_output_stems={path_output_stems} - path_audio={path_audio}")
    cmd = f"spleeter separate -p spleeter:{stems}stems -o {path_output_stems} {path_audio}"
    subprocess.run(["bash", "-c", cmd], check=True)


class SpleeterClient:
    STATUS_OK = "ok"
    STATUS_PROCESSING = "processing"
    STATUS_ERROR = "error"

    def __init__(self):
        ...

    async def _run_spleeter_task(self, path_audio: Path, stems: T_Stems):
        loop = asyncio.get_event_loop()
        try:
            # Ejecutar spleeter sin bloquear el loop
            await loop.run_in_executor(None, run_cmd_spleeter, path_audio, path_output_stems, stems)
            # Convertir WAV a MP3
            for path_wav in path_audio.parent.glob("*.wav"):
                convert_audio_to_mp3(path_in=path_wav, quality=0, delete_old=True)
            path_audio.rename(path_audio.with_name("original.mp3"))
            write_info(path_audio=path_audio, status=self.STATUS_OK)
        except Exception:
            logger.exception("Error en Spleeter task")
            write_info(path_audio=path_audio, status=self.STATUS_ERROR)

    def run_spleeter_job(self, *, path_audio: Path, stems: T_Stems, job_id: str) -> str:
        # Guardar info.json inicial
        write_info(path_audio=path_audio, status=self.STATUS_PROCESSING)
        # Crear tarea asincrónica fire-and-forget
        asyncio.create_task(self._run_spleeter_task(path_audio, stems))
        # Retornar inmediatamente
        return job_id
