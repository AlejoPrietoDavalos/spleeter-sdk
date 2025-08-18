import logging
import os

def configure_logging():
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO").upper(),
        format="[%(levelname)s] %(filename)s:%(lineno)d|%(asctime)s - %(message)s"
    )
