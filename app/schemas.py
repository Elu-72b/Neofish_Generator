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
