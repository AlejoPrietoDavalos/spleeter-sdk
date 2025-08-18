import zipfile
import io

from fastapi import HTTPException
from fastapi.responses import StreamingResponse

from spleeter_sdk.const import path_output_stems


async def _download(*, job_id: str):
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
