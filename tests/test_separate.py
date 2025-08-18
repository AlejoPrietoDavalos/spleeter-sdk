from typing import Optional
from pathlib import Path
import logging
import time

from requests import Response
import requests

logger = logging.getLogger(__name__)


def post_file(url: str, path_file: Path, params: Optional[dict] = None) -> Response:
    files = {"file": (path_file.name, open(path_file, "rb"))}
    return requests.post(url, params=params, files=files)


def test_separate_wait_and_download(
        path_audio_test: Path,
        url_separate: str,
        url_check_status: str,
        url_download: str,
):
    response_separate = post_file(url=url_separate, path_file=path_audio_test, params={"stems": 5})
    response_separate.raise_for_status()
    logger.info(response_separate.json())

    job_id: str = response_separate.json()["job_id"]

    logger.info("---")
    is_job_ok = False
    while not is_job_ok:
        response_check_status = requests.get(url_check_status, params={"job_id": job_id})
        response_check_status.raise_for_status()
        logger.info(response_check_status.json())
        
        status = response_check_status.json()["status"]
        if status == "ok":
            is_job_ok = True
            logger.info("Job is successfull.")
        else:
            seconds_to_wait = 5
            logger.info(f"Wait {seconds_to_wait} seconds.")
            time.sleep(seconds_to_wait)
    logger.info("---")


def test_separate_and_download_audios_spleeter(url_separate: str, url_download: str):
    # Se obtiene el job_id de la respuesta y lo descargamos.
    job_id = ""#response_post_file.json()["job_id"]
    response_download_file = requests.get(url_download, params={"job_id": job_id}, stream=True)
    response_download_file.raise_for_status()

    path_downloads = Path("data") / "downloads"
    path_downloads.mkdir(exist_ok=True, parents=True)

    path_zip = path_downloads / f"{job_id}.zip"
    with open(path_zip, "wb") as f:
        for chunk in response_download_file.iter_content(chunk_size=8192):
            f.write(chunk)

    print(f"ZIP descargado y guardado en: {path_zip}")
