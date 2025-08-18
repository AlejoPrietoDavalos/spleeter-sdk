from typing import List
from pathlib import Path
import zipfile
import io

from fastapi import HTTPException
from fastapi.responses import StreamingResponse

from spleeter_sdk.const import path_output_stems


def get_paths_to_zip(*, path_job_id: Path) -> List[Path]:
    paths_to_zip = list(path_job_id.glob(f"*.mp3"))
    if not paths_to_zip:
        raise HTTPException(status_code=404, detail="No mp3 files found")
    
    path_info = path_job_id / "info.json"
    if not path_info.exists():
        raise HTTPException(status_code=404, detail="No path_info.")
    
    paths_to_zip.append(path_info)
    return paths_to_zip


async def download(*, job_id: str):
    path_job_id = path_output_stems / job_id
    if not path_job_id.exists():
        raise HTTPException(status_code=400, detail=f"Invalid job_id.")

    paths_to_zip = get_paths_to_zip(path_job_id=path_job_id)

    zip_io = io.BytesIO()
    with zipfile.ZipFile(zip_io, mode="w") as zf:
        for path_to_zip in paths_to_zip:
            zf.write(path_to_zip, arcname=path_to_zip.name)
    zip_io.seek(0)

    return StreamingResponse(
        zip_io,
        media_type="application/x-zip-compressed",
        headers={"Content-Disposition": f"attachment; filename={job_id}.zip"}
    )
