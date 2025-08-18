import json

from fastapi import HTTPException
from fastapi.responses import JSONResponse

from spleeter_sdk.const import path_output_stems


async def check_status(job_id: str):
    path_info = path_output_stems / job_id / "info.json"
    if not path_info.exists():
        raise HTTPException(status_code=400, detail=f"Invalid `job_id`  is not exists.")

    with open(path_info, "r") as f:
        info = json.load(f)
        status: str = info["status"]
    return JSONResponse(content={"job_id": job_id, "status": status})
