// DOM要素
const $ = (sel) => document.querySelector(sel);
const inputEl   = $("#ragInput");
const btnEl     = $("#ragBtn");
const statusEl  = $("#ragStatus");
const ansBoxEl  = $("#ragAnswer");
const loadingEl = $("#loading");
const closeBtnEl = $("#ragClose");

// 特殊文字もエスケープ
const escapeHTML = (s) =>
  String(s).replace(/[&<>"']/g, (m) => ({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }[m]));


async function runRAG(query) {
  statusEl.textContent = "検索中…";
  ansBoxEl.style.display = "none";
  loadingEl.style.display = "inline-block";
  closeBtnEl.style.display = "none";

  try {
    const res = await fetch("/api/rag", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query })
    });
    const data = await res.json();

    if (!res.ok) throw new Error((data && data.error) || `HTTP ${res.status}`);
    const display =
      typeof data === "string"             ? data :
      (data && typeof data.answer === "string") ? data.answer :
      (data && data.error)                 ? `エラー: ${data.error}` :
                                              JSON.stringify(data);

    ansBoxEl.textContent = display;
    ansBoxEl.style.display = "block";
    statusEl.textContent = "完了";
    closeBtnEl.style.display = "inline-block";
  } catch (e) {
    statusEl.textContent = `通信エラー: ${e.message}`;
  } finally {
    loadingEl.style.display = "none";
  }
}
closeBtnEl.addEventListener("click", () => {
  ansBoxEl.style.display = "none";
  ansBoxEl.textContent = "";
  closeBtnEl.style.display = "none";
  statusEl.textContent = "";
} )

// 送信ハンドラ
function handleSubmit() {
  const q = inputEl.value.trim();
  if (!q) {
    statusEl.innerHTML = '<span class="err">質問を入力してください</span>';
    return;
  }
  runRAG(q);
}

// イベント
btnEl.addEventListener("click", handleSubmit);
inputEl.addEventListener("keydown", (e) => {
  if (e.key === "Enter") handleSubmit();
});

// 入力クリア
function clearAll() {
  data.length = 0;
  inputEl.innerHTML = "";
  localStorage.removeItem("textContent");
}