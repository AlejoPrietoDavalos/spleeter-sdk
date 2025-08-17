from typing import Literal
from pathlib import Path
import subprocess
import logging
import shutil
import uuid
import zipfile
import io

from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.responses import JSONResponse, StreamingResponse

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

app = FastAPI()

T_Stems = Literal[2, 4, 5]
ALLOWED_STEMS = (2, 4, 5)
DEFAULT_STEMS = 5

path_tmp_spleeter = Path(".tmp_spleeter")
path_tmp_spleeter.mkdir(exist_ok=True)

path_output_stems = Path("output_stems")
path_output_stems.mkdir(parents=True, exist_ok=True)


def generate_job_id() -> str:
    return str(uuid.uuid4())


def run_spleeter(path_audio: Path, path_root: Path, stems: T_Stems = DEFAULT_STEMS) -> None:
    """
    - TODO: https://github.com/deezer/spleeter/wiki/2.-Getting-started#using-models-up-to-16khz
    """
    if stems not in ALLOWED_STEMS:
        raise ValueError(f"Invalid stem {stems}.")

    logger.info(f"- Run spleeter - path_audio={path_audio} -> path_out={path_root}")

    cmd = (
        f"spleeter separate -p spleeter:{stems}stems "
        f"-o {path_root} "
        f"{path_audio}"
    )
    subprocess.run(["bash", "-c", cmd], check=True)


@app.post("/separate")
async def separate(
    stems: int = DEFAULT_STEMS,
    file: UploadFile = File(...)
):
    """
    Genera un `job_id` y lo retorna en caso de que la ejecución termine exitosa. Al
    terminar 
    """
    if stems not in ALLOWED_STEMS:
        raise HTTPException(status_code=400, detail=f"Invalid stems {stems}")

    job_id = generate_job_id()
    path_tmp = path_output_stems / f"{job_id}.mp3"

    try:
        with path_tmp.open("wb") as f:
            shutil.copyfileobj(file.file, f)

        run_spleeter(path_audio=path_tmp, path_root=path_output_stems, stems=stems)

        return JSONResponse(content={"status": "done", "job_id": job_id})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if path_tmp.exists():
            path_tmp.unlink()


@app.get("/download")
async def download_results(job_id: str = Query(...)):
    path_job_id = path_output_stems / job_id
    if not path_job_id.exists():
        raise HTTPException(status_code=400, detail=f"Invalid job_id.")

    suffix = "wav"  #"mp3"  # FIXME: Encontrar el script para pasar de .mp3 -> .wav.
    paths_audios = list(path_job_id.glob(f"*.{suffix}"))
    if not paths_audios:
        raise HTTPException(status_code=404, detail="No mp3 files found")

    zip_io = io.BytesIO()
    with zipfile.ZipFile(zip_io, mode="w") as zf:
        for file_path in paths_audios:
            zf.write(file_path, arcname=file_path.name)
    zip_io.seek(0)

    return StreamingResponse(
        zip_io,
        media_type="application/x-zip-compressed",
        headers={"Content-Disposition": f"attachment; filename={job_id}.zip"}
    )