import os
import random
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from PIL import Image

from app.schemas import KeywordInput

load_dotenv()  # Docker外で直接実行したときも .env を読めるように

_client: genai.Client | None = None

TEXT_MODEL = "gemini-2.5-flash"
IMAGE_MODEL = "gemini-2.5-flash-image"

ASSETS_DIR = Path(__file__).parent / "assets" / "base_fish"

# 種名 → (参照画像ファイル名, 形態の言語化)
BASE_FISH = {
    "マドジョウ": (
        "madojou.png",
        "細長い円筒形の体、茶褐色の地に細かい暗色斑点、口の周りに10本のひげ",
    ),
    "ホトケドジョウ": (
        "hotokedojou.png",
        "ずんぐりと短く丸みのある体、薄い茶色の地に細かい斑点、8本のひげ",
    ),
    "スジシマドジョウ": (
        "sujishimadojou.png",
        "体側に太い暗色の縦条(すじ)が頭部から尾びれまで連続して走る小型のドジョウ",
    ),
    "シマドジョウ": (
        "shimadojou.png",
        "体側に丸い暗色斑点が点列状に規則正しく並ぶドジョウ",
    ),
}

BACKGROUND_PROMPT = {
    "川底": "砂と小石と水草のある自然な川底",
    "水流": "透明な水が勢いよく流れる渓流の中",
    "ポップ": "カラフルでポップな水玉やスターが飛び交う楽しい空間",
    "宇宙": "星雲と惑星が輝く幻想的な宇宙空間",
}

MOOD_PROMPT = {
    "写真風": "本物の水中写真のようなフォトリアルな質感",
    "かわいい": "丸みと大きな瞳を強調した、やわらかくかわいいイラスト",
    "ジブリ風": "手描きアニメ映画のような温かみのある水彩調イラスト",
    "ホラー": "薄暗く不気味な、ホラー映画のポスターのような雰囲気",
}

IMAGE_PROMPT = """添付した画像は「{base_fish}」というドジョウです。
このドジョウの体型・模様の特徴({features})を忠実に保ったまま、
以下の設定で新種のドジョウのイラストを1枚生成してください。

- この新種の和名: {name}
- 和名の元になったキーワード: {keywords}
- キーワードの世界観を、体の色彩や模様のアクセント、小物として反映する
- 背景: {background}
- 全体の雰囲気: {mood}
- ドジョウらしさ(細長い体・ひげ・底生魚の特徴)は必ず維持する
- 画像内に文字は入れない
"""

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


def pick_base_fish() -> str:
    """4種からランダムに1種選ぶ"""
    return random.choice(list(BASE_FISH))


def generate_image(name: str, keywords: list[str], background: str, mood: str) -> tuple[bytes, str]:
    """画像(PNGバイト列)と、選ばれたベース種名を返す"""
    base_fish = pick_base_fish()
    filename, features = BASE_FISH[base_fish]

    prompt = IMAGE_PROMPT.format(
        base_fish=base_fish,
        features=features,
        name=name,
        keywords="、".join(keywords),
        background=BACKGROUND_PROMPT[background],
        mood=MOOD_PROMPT[mood],
    )

    # 参照画像があれば一緒に渡す(なければテキストのみでフォールバック)
    contents: list = [prompt]
    ref_path = ASSETS_DIR / filename
    if ref_path.exists():
        contents.append(Image.open(ref_path))

    response = get_client().models.generate_content(
        model=IMAGE_MODEL,
        contents=contents,
    )

    for part in response.candidates[0].content.parts:
        if part.inline_data is not None:
            return part.inline_data.data, base_fish

    raise RuntimeError("画像が生成されませんでした")
