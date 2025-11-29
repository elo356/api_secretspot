from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import json, os
from pathlib import Path

app = FastAPI()

# ================== CORS ==================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# ================== RUTAS LOCALES ==================
BASE_DIR = Path(__file__).resolve().parent
CONTENT_PATH = BASE_DIR / "content.json"

IMAGE_DIR = BASE_DIR / "static/images"
VIDEO_DIR = BASE_DIR / "static/videos"

IMAGE_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_DIR.mkdir(parents=True, exist_ok=True)

# Servir archivos estáticos
app.mount("/static", StaticFiles(directory="static"), name="static")

DEFAULT_CONTENT = {
    "header_video": "",
    "servicios": [],
    "sobre_nosotros": "",
    "foto_grupal": "",
    "equipo": [],
    "galeria": []
}

# ================== FUNCIONES ==================
def load_content():
    if CONTENT_PATH.exists():
        with open(CONTENT_PATH, "r") as f:
            data = json.load(f)
    else:
        data = DEFAULT_CONTENT.copy()

    return data

def save_content(data):
    with open(CONTENT_PATH, "w") as f:
        json.dump(data, f, indent=4)

def save_local_file(file: UploadFile, folder: Path):
    ext = file.filename.split(".")[-1]
    filename = f"{os.urandom(6).hex()}.{ext}"
    filepath = folder / filename

    with open(filepath, "wb") as f:
        f.write(file.file.read())

    return f"/static/{folder.name}/{filename}"

# ================== ENDPOINTS ==================

@app.get("/content")
def get_content():
    return load_content()

@app.post("/upload-video")
async def upload_video(file: UploadFile = File(...)):
    url = save_local_file(file, VIDEO_DIR)

    data = load_content()
    data["header_video"] = url
    save_content(data)

    return {"message": "ok", "url": url}

@app.post("/upload-image")
async def upload_image(
    section: str = Form(...),
    categoria: str = Form(None),
    file: UploadFile = File(...)
):
    data = load_content()

    if section not in data:
        raise HTTPException(400, "Sección no válida")

    url = save_local_file(file, IMAGE_DIR)

    if section == "galeria":
        data["galeria"].append({"url": url, "categoria": categoria})
    elif isinstance(data[section], list):
        data[section].append(url)
    else:
        data[section] = url

    save_content(data)
    return {"message": "ok", "url": url}

@app.delete("/delete-image")
def delete_image(section: str, url: str):
    data = load_content()

    if section not in data:
        raise HTTPException(400, "La sección no existe")

    # eliminar archivo físico
    path = BASE_DIR / url.lstrip("/")
    if path.exists():
        os.remove(path)

    # borrar del json
    if isinstance(data[section], list):
        if section == "galeria":
            data[section] = [i for i in data[section] if i["url"] != url]
        else:
            data[section] = [i for i in data[section] if i != url]
    else:
        data[section] = ""

    save_content(data)
    return {"message": "Imagen eliminada correctamente"}

# Login igual
PANEL_USER = "tsc_admin"
PANEL_PASS = "secretspot_admin3421"

@app.post("/login")
async def login(username: str = Form(...), password: str = Form(...)):
    if username == PANEL_USER and password == PANEL_PASS:
        return {"success": True, "token": "secret-token-123"}
    else:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
