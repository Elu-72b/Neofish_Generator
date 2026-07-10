from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class KeywordInput(BaseModel):
    text: str
    mode: Literal["convert", "asis"] = "convert"  # 既定は従来どおり変換

    @field_validator("text")
    @classmethod
    def check_text(cls, text: str) -> str:
        text = text.strip()
        if len(text) > 20:
            raise ValueError("キーワードは1つ20文字以内で入力してください")
        return text


class GenerateNameRequest(BaseModel):
    keywords: list[KeywordInput] = Field(min_length=1, max_length=3)

    @field_validator("keywords")
    @classmethod
    def drop_empty(cls, keywords: list[KeywordInput]) -> list[KeywordInput]:
        # text が空の行は捨てる(フロントで未入力の枠を送ってきた場合の保険)
        cleaned = [kw for kw in keywords if kw.text]
        if not cleaned:
            raise ValueError("キーワードを1つ以上入力してください")
        return cleaned


class GenerateNameResponse(BaseModel):
    name: str


class Background(str, Enum):
    """背景の選択肢。Enumにすることで、この4つ以外はFastAPIが自動で422にする"""
    kawazoko = "川底"
    suiryu = "水流"
    pop = "ポップ"
    uchu = "宇宙"


class Mood(str, Enum):
    photo = "写真風"
    kawaii = "かわいい"
    ghibli = "ジブリ風"
    horror = "ホラー"


class GenerateImageRequest(BaseModel):
    # name はユーザーが編集した和名が来ることもある(ブランチ02b)。サーバー側でも防御する
    name: str = Field(min_length=1, max_length=30)
    keywords: list[str] = Field(min_length=1, max_length=3)
    background: Background
    mood: Mood

    @field_validator("name")
    @classmethod
    def check_name(cls, name: str) -> str:
        name = name.strip()
        if not name.endswith("ドジョウ"):
            raise ValueError("和名は「ドジョウ」で終わる必要があります")
        return name


class GenerateImageResponse(BaseModel):
    image: str        # base64エンコードしたPNG
    base_fish: str    # 選ばれたベース種(画面に「ベース: マドジョウ」と出せる)
