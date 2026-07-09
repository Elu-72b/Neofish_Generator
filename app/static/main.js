const nameBtn = document.getElementById("generate-name-btn");
const errorMessage = document.getElementById("error-message");
// 変更: nameResult は <p> ではなく <input> になった
const nameResultArea = document.getElementById("name-result-area");
const nameResult = document.getElementById("name-result");
const resetNameBtn = document.getElementById("reset-name-btn");

// state に「生成されたままの和名」も持たせる(戻すボタン用)
const state = { name: null, generatedName: null, keywords: [] };

// 編集後の和名を整えて返す(空なら null)
function normalizeName(value) {
  const name = value.trim();
  if (!name) return null;
  return name.endsWith("ドジョウ") ? name : `${name}ドジョウ`;
}

function showError(message) {
  errorMessage.textContent = message;
  errorMessage.hidden = false;
}

function clearError() {
  errorMessage.hidden = true;
}

function collectKeywords() {
  return [
    ["kw1", "mode1"],
    ["kw2", "mode2"],
    ["kw3", "mode3"],
  ]
    .map(([textId, modeId]) => ({
      text: document.getElementById(textId).value.trim(),
      mode: document.getElementById(modeId).value,
    }))
    .filter((kw) => kw.text !== "");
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
      body: JSON.stringify({ keywords }), // keywords は [{text, mode}] の配列
    });
    const data = await res.json();
    if (!res.ok) {
      showError(data.detail ?? "エラーが発生しました");
      return;
    }
    state.name = data.name;
    state.generatedName = data.name;
    // ★画像生成(03)は文字列の配列を期待するので、text だけ取り出して保持する
    state.keywords = keywords.map((kw) => kw.text);
    nameResult.value = data.name;
    nameResultArea.hidden = false;
  } catch {
    showError("通信に失敗しました。ネットワークを確認してください。");
  } finally {
    nameBtn.disabled = false;
    nameBtn.textContent = "新種ドジョウを発見する";
  }
});

// 書き換えのたびに state.name を更新(空のときは null にしておく)
nameResult.addEventListener("input", () => {
  state.name = normalizeName(nameResult.value);
});

// 入力欄を離れたとき、「ドジョウ」を自動補完した結果を見た目にも反映する
nameResult.addEventListener("blur", () => {
  if (state.name) nameResult.value = state.name;
});

// 生成されたままの和名に戻す
resetNameBtn.addEventListener("click", () => {
  state.name = state.generatedName;
  nameResult.value = state.generatedName ?? "";
});

// 画像生成(ブランチ03)の前に呼ぶ: 編集後の和名が有効かチェック
function validateEditedName() {
  if (!state.name) {
    showError(
      "和名が空です。和名を入力するか「生成された和名に戻す」を押してください",
    );
    return false;
  }
  return true;
}
