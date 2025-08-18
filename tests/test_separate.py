from typing import Optional
from pathlib import Path
import logging

from requests import Response
import requests

logger = logging.getLogger(__name__)


def post_file(url: str, path_file: Path, params: Optional[dict] = None) -> Response:
    files = {"file": (path_file.name, open(path_file, "rb"))}
    return requests.post(url, params=params, files=files)


def test_separate(url_separate: str, path_audio_test: Path):
    url_separate: str
    response = post_file(url=url_separate, path_file=path_audio_test, params={"stems": 5})
    response.raise_for_status()
    logger.info(response.json())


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
