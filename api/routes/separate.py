import shutil
from pathlib import Path
import uuid

from fastapi import UploadFile
from fastapi.responses import JSONResponse

from spleeter_sdk.const import DEFAULT_STEMS, path_output_stems
from spleeter_sdk.client import SpleeterClient


def generate_job_id() -> str:
    return str(uuid.uuid4())


def save_audio_file(*, file: UploadFile, path_audio: Path) -> Path:
    with path_audio.open("wb") as f:
        shutil.copyfileobj(file.file, f)


async def separate(*, file: UploadFile, stems: int = DEFAULT_STEMS):
    """
    Genera un `job_id` y lo retorna en caso de que la ejecución termine exitosa. Al
    terminar 
    """
    SUFFIX_INPUT = ".mp3"   # FIXME: No tiene por que siempre venir en .mp3, aunque sea liviano.
    spleeter_client = SpleeterClient()
    
    job_id = generate_job_id()
    # El folder de output con el mismo nombre que el fichero.
    path_folder_output = path_output_stems / job_id
    path_folder_output.mkdir(exist_ok=True)
    path_audio = path_folder_output / f"{job_id}.mp3"
    save_audio_file(file=file, path_audio=path_audio)

    job_id = spleeter_client.run_spleeter_job(path_audio=path_audio, stems=stems, job_id=job_id)

    return JSONResponse(content={"job_id": job_id, "status": "processing"})
