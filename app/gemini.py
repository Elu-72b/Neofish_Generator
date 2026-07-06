import os

from dotenv import load_dotenv
from google import genai

load_dotenv()  # Docker外で直接実行したときも .env を読めるように

_client: genai.Client | None = None

TEXT_MODEL = "gemini-2.5-flash"

NAME_PROMPT = """あなたは新種のドジョウに和名を付ける命名の専門家です。
以下のキーワードから、新種ドジョウの和名を1つだけ作ってください。

キーワード: {keywords}

ルール:
- キーワードをカタカナに変換し、必要なら関連する語をカタカナで補って組み合わせる
- 必ず「ドジョウ」で終わる
- 全体で25文字以内
- 実在のドジョウ和名(例: トウカイナガレホトケドジョウ)のような学術的な響きにする
- 出力は和名のみ。説明や記号は一切付けない
"""


def get_client() -> genai.Client:
    """Geminiクライアントを1回だけ作って使い回す"""
    global _client
    if _client is None:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("環境変数 GEMINI_API_KEY が設定されていません")
        _client = genai.Client(api_key=api_key)
    return _client


def generate_name(keywords: list[str]) -> str:
    prompt = NAME_PROMPT.format(keywords="、".join(keywords))
    response = get_client().models.generate_content(
        model=TEXT_MODEL,
        contents=prompt,
    )
    name = (response.text or "").strip()
    if not name:
        raise RuntimeError("和名を生成できませんでした")
    # モデルが「ドジョウ」を付け忘れたときの保険
    if not name.endswith("ドジョウ"):
        name += "ドジョウ"
    return name
