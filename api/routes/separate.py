import shutil
import uuid

from fastapi import UploadFile, HTTPException, File
from fastapi.responses import JSONResponse

from spleeter_sdk.const import ALLOWED_STEMS, DEFAULT_STEMS, path_output_stems
from spleeter_sdk.client import SpleeterClient


def generate_job_id() -> str:
    return str(uuid.uuid4())


async def _separate(*, file: UploadFile, stems: int = DEFAULT_STEMS):
    """
    Genera un `job_id` y lo retorna en caso de que la ejecución termine exitosa. Al
    terminar 
    """
    if stems not in ALLOWED_STEMS:
        raise HTTPException(status_code=400, detail=f"Invalid stems {stems}")

    job_id = generate_job_id()
    spleeter_client = SpleeterClient(path_output_stems=path_output_stems)

    # El folder de output con el mismo nombre que el fichero.
    path_output_spleeter = spleeter_client.path_output_stems / job_id
    path_output_spleeter.mkdir(exist_ok=True)
    path_audio_tmp = path_output_spleeter / f"{job_id}.mp3"
    #logger.info(path_output_spleeter)
    #logger.info(path_audio_tmp)

    try:
        with path_audio_tmp.open("wb") as f:
            shutil.copyfileobj(file.file, f)

        spleeter_client.run_spleeter(path_audio=path_audio_tmp, stems=stems)

        return JSONResponse(content={"status": "done", "job_id": job_id})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if path_audio_tmp.exists():
            path_audio_tmp.unlink()
