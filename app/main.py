import base64
import logging
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

from app.schemas import (
    GenerateImageRequest,
    GenerateImageResponse,
    GenerateNameRequest,
    GenerateNameResponse,
)
from app import gemini, imaging

app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")
logger = logging.getLogger("uvicorn.error")  # ← 追加


@app.get("/", response_class=HTMLResponse)
async def index():
    with open("app/static/index.html", encoding="utf-8") as f:
        return f.read()


@app.post("/api/generate-name", response_model=GenerateNameResponse)
async def generate_name_api(body: GenerateNameRequest):
    try:
        name = gemini.generate_name(body.keywords)   # ← ダミーをやめて本物を呼ぶ
    except Exception:
        logger.exception("和名生成に失敗")
        raise HTTPException(
            status_code=502,
            detail="和名の生成に失敗しました。少し待ってからもう一度お試しください。",
        )
    return GenerateNameResponse(name=name)


@app.post("/api/generate-image", response_model=GenerateImageResponse)
async def generate_image_api(body: GenerateImageRequest):
    try:
        raw_image, base_fish = gemini.generate_image(
            name=body.name,
            keywords=body.keywords,
            background=body.background.value,
            mood=body.mood.value,
        )
        named_image = imaging.add_name_to_image(raw_image, body.name)
    except Exception:
        logger.exception("画像生成に失敗")
        raise HTTPException(
            status_code=502,
            detail="画像の生成に失敗しました。少し待ってからもう一度お試しください。",
        )
    return GenerateImageResponse(
        image=base64.b64encode(named_image).decode(),
        base_fish=base_fish,
    )