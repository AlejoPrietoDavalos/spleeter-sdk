from pathlib import Path
from dotenv import load_dotenv
import logging
import os

import pytest

load_dotenv()
logging.basicConfig(level=os.getenv("LOG_LEVEL"))


@pytest.fixture
def path_resources():
    return Path("tests") / "resources"


@pytest.fixture
def path_audio_test(path_resources: Path):
    """Audio de test Isolation Joy Division."""
    return path_resources / "5ViMA_qDKTU.mp3"


@pytest.fixture
def url_base():
    port = int(os.getenv("PORT"))
    url_base = f"http://localhost:{port}"  # FIXME: Puerto 8001.
    return url_base


@pytest.fixture
def url_separate(url_base: str):
    return f"{url_base}/separate"


@pytest.fixture
def url_download(url_base: str):
    return f"{url_base}/download"


@pytest.fixture
def url_check_status(url_base: str):
    return f"{url_base}/check_status"