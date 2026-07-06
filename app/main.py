from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

from app.schemas import GenerateNameRequest, GenerateNameResponse

app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def index():
    with open("app/static/index.html", encoding="utf-8") as f:
        return f.read()


@app.post("/api/generate-name", response_model=GenerateNameResponse)
async def generate_name_api(body: GenerateNameRequest):
    # いったんダミーを返す(次のコミットで本物に差し替え)
    return GenerateNameResponse(name="ダミードジョウ")
