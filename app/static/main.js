const nameBtn = document.getElementById("generate-name-btn");
const nameResult = document.getElementById("name-result");
const errorMessage = document.getElementById("error-message");

// あとで画像生成でも使うので、生成した和名とキーワードを保持しておく
const state = { name: null, keywords: [] };

function showError(message) {
  errorMessage.textContent = message;
  errorMessage.hidden = false;
}

function clearError() {
  errorMessage.hidden = true;
}

function collectKeywords() {
  return ["kw1", "kw2", "kw3"]
    .map((id) => document.getElementById(id).value.trim())
    .filter((v) => v !== "");
}

nameBtn.addEventListener("click", async () => {
  clearError();
  const keywords = collectKeywords();
  if (keywords.length === 0) {
    showError("キーワードを1つ以上入力してください");
    return;
  }

  nameBtn.disabled = true;
  nameBtn.textContent = "命名中…";

  try {
    const res = await fetch("/api/generate-name", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ keywords }),
    });
    const data = await res.json();
    if (!res.ok) {
      showError(data.detail ?? "エラーが発生しました");
      return;
    }
    state.name = data.name;
    state.keywords = keywords;
    nameResult.textContent = data.name;
    nameResult.hidden = false;
  } catch {
    showError("通信に失敗しました。ネットワークを確認してください。");
  } finally {
    nameBtn.disabled = false;
    nameBtn.textContent = "新種ドジョウを発見する";
  }
});
