import os

from dotenv import load_dotenv
from google import genai

from app.schemas import KeywordInput

load_dotenv()  # Docker外で直接実行したときも .env を読めるように

_client: genai.Client | None = None

TEXT_MODEL = "gemini-2.5-flash"

NAME_PROMPT = """あなたは新種のドジョウに和名を付ける命名の専門家です。
以下のキーワードから、新種ドジョウの和名を1つだけ作ってください。

キーワード(それぞれの扱い方に従うこと):
{keywords}

ルール:
- 「変換」の語は、漢字をカタカナに直すか、自然な略称にして和名に組み込む
- 「そのまま」の語は、変換せずその表記のまま和名に必ず含める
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


def _format_keywords(keywords: list[KeywordInput]) -> str:
    lines = []
    for kw in keywords:
        if kw.mode == "asis":
            lines.append(f'- 「{kw.text}」… そのまま(この表記のまま和名に入れる)')
        else:
            lines.append(f'- 「{kw.text}」… 変換(カタカナまたは略称にして和名に入れる)')
    return "\n".join(lines)


def generate_name(keywords: list[KeywordInput]) -> str:
    prompt = NAME_PROMPT.format(keywords=_format_keywords(keywords))
    response = get_client().models.generate_content(
        model=TEXT_MODEL,
        contents=prompt,
    )
    name = (response.text or "").strip()
    if not name:
        raise RuntimeError("和名を生成できませんでした")
    if not name.endswith("ドジョウ"):
        name += "ドジョウ"
    return name
