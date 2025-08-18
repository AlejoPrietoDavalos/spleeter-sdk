"""
- TODO: Agregar seguridad a la API. O ver si mejor se
puede tener como interno del servidor en otro servicio.
- TODO: Cuando la API levanta, debería descargar los modelos de los diferentes stems.
"""
import logging
import traceback

from fastapi import FastAPI, UploadFile, File, Query, HTTPException

from spleeter_sdk.const import DEFAULT_STEMS, ALLOWED_STEMS
from api.routes.separate import separate
from api.routes.download import download
from api.routes.check_status import check_status
from api.logs import configure_logging

configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI()


@app.post("/separate")
async def _separate(file: UploadFile = File(...), stems: int = DEFAULT_STEMS):
    if stems not in ALLOWED_STEMS:
        raise HTTPException(status_code=400, detail=f"Invalid stems {stems}")

    try:
        return await separate(file=file, stems=stems)
    except Exception as e:
        logger.error(traceback.format_exc())
        logger.error(e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/check_status")
async def _check_status(job_id: str = Query(...)):
    try:
        return await check_status(job_id=job_id)
    except Exception as e:
        logger.error(traceback.format_exc())
        logger.error(e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/download")
async def _download(job_id: str = Query(...)):
    try:
        return await download(job_id=job_id)
    except Exception as e:
        logger.error(traceback.format_exc())
        logger.error(e)
        raise HTTPException(status_code=500, detail=str(e))
