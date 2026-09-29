from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
import os
import uuid

app = FastAPI(title="Hardware Vault Transfer Server")

UPLOAD_DIR = "uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)

files = {}


@app.get("/")
def home():
    return {
        "status": "online",
        "service": "Hardware Vault Transfer Server"
    }


@app.post("/upload")
async def upload_file(
    encrypted_file: UploadFile = File(...),
    pin: str = Form(...)
):

    if len(pin) != 6 or not pin.isdigit():
        raise HTTPException(
            status_code=400,
            detail="PIN must be exactly 6 digits"
        )

    file_id = str(uuid.uuid4())

    filename = f"{file_id}.enc"

    file_path = os.path.join(
        UPLOAD_DIR,
        filename
    )

    data = await encrypted_file.read()

    with open(file_path, "wb") as f:
        f.write(data)

    files[file_id] = {
        "filename": encrypted_file.filename,
        "path": file_path,
        "pin": pin
    }

    return {
        "success": True,
        "file_id": file_id,
        "filename": encrypted_file.filename
    }


@app.get("/download/{file_id}")
def download_file(file_id: str):

    if file_id not in files:
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    info = files[file_id]

    return FileResponse(
        info["path"],
        filename=info["filename"],
        media_type="application/octet-stream"
    )


@app.get("/pin/{file_id}")
def get_pin(file_id: str):

    if file_id not in files:
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    return {
        "pin": files[file_id]["pin"]
    }