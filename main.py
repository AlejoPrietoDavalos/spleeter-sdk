import logging
import zipfile
import io
import os

from fastapi import FastAPI, UploadFile, File, Query

from spleeter_sdk.const import DEFAULT_STEMS
from api.routes.separate import _separate
from api.routes.download import _download

logging.basicConfig(level=os.getenv("LOG_LEVEL"))
logger = logging.getLogger(__name__)

app = FastAPI()


@app.post("/separate")
async def separate(file: UploadFile = File(...), stems: int = DEFAULT_STEMS):
    return await _separate(file=file, stems=stems)


@app.get("/download")
async def download_results(job_id: str = Query(...)):
    return await _download(job_id=job_id)
