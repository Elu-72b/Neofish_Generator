from pydantic import BaseModel, Field, field_validator


class GenerateNameRequest(BaseModel):
    # 「1〜3個のリスト」という制約はFastAPIが自動でチェックしてくれる
    keywords: list[str] = Field(min_length=1, max_length=3)

    @field_validator("keywords")
    @classmethod
    def check_keywords(cls, keywords: list[str]) -> list[str]:
        # 前後の空白を除き、空文字だけの要素は捨てる
        cleaned = [k.strip() for k in keywords if k.strip()]
        if not cleaned:
            raise ValueError("キーワードを1つ以上入力してください")
        if any(len(k) > 20 for k in cleaned):
            raise ValueError("キーワードは1つ20文字以内で入力してください")
        return cleaned


class GenerateNameResponse(BaseModel):
    name: str
