async function generate() {
  const kw1 = document.getElementById("kw1").value;
  const kw2 = document.getElementById("kw2").value;
  const result = document.getElementById("result");
  result.innerHTML = "生成中...";

  const res = await fetch("/generate/image", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ keyword1: kw1, keyword2: kw2 }),
  });
  const data = await res.json();
  result.innerHTML = `<p>${data.name}</p><img src="data:image/png;base64,${data.image}" alt="${data.name}">`;
}
