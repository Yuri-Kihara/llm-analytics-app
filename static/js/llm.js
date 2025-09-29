document.addEventListener("DOMContentLoaded", () => {
  const statsBtn = document.getElementById("btn-stats");
  const statsResult = document.getElementById("stats-result");
  const statsClose = document.getElementById("btn-close-stats")

  const llmBtn = document.getElementById("btn-llm");
  const llmResult = document.getElementById("llm-result");

  function attachCloseButton(container, onClick) {
    const old = container.parentElement.querySelector(".btn-close-inline")
    if (old) old.remove();
    const btn = document.createElement("button");
    btn.textContent = "閉じる";
    btn.className = "btn btn-close-inline mt-2";
    btn.addEventListener("click", () => {
      onClick();
      btn.remove();
    });
    container.insertAdjacentElement("afterend", btn);
    
  }

  // --- 集計データ表示 ---
  statsBtn.addEventListener("click", async () => {
    statsResult.innerHTML = "<p>読み込み中...</p>";
    try {
      const res = await fetch("/api/stats");
      const d = await res.json();

      // 整形したHTMLを構築
      let html = "";

      // 平均年齢
      html += `<p><strong>平均年齢：</strong> ${d.mean_age.toFixed(2)} 歳</p>`;

      // 分娩方法別 件数・割合
      html += `<h5>【分娩方法 別件数】</h5><ul>`;
      const mapping = { ND: "自然経膣", VE: "吸引分娩", CS: "帝王切開", eCS: "緊急帝王切開" };
      const order = ["ND", "VE", "CS", "eCS"];
      order.forEach(key => {
        if (d.deliver_counts?.[key]) {
          html += `<li>${mapping[key]}：${d.deliver_counts[key]} 件 (${d.deliver_ratios[key]}%)</li>`;
        }
      });
      html += `</ul>`;

      // 分娩方法別 平均出血量
      html += `<h5>【分娩方法別 平均出血量】</h5><ul>`;
      Object.entries(d.blood_loss_by_way || {}).forEach(([way, val]) => {
        html += `<li>${way}：${val.toFixed(2)} ml</li>`;
      });
      html += `</ul>`;

      // 出生体重
      html += `<h5>【出生体重】</h5>`;
      html += `<ul>
        <li>平均：${d.baby_weight_mean.toFixed(0)} g</li>
        <li>中央値：${d.baby_weight_desc["50%"].toFixed(0)} g</li>
        <li>最小：${d.baby_weight_desc.min.toFixed(0)} g</li>
        <li>最大：${d.baby_weight_desc.max.toFixed(0)} g</li>
      </ul>`;

      // 出生週数
      html += `<h5>【出生週数】</h5><ul>`;
      Object.entries(d.week_counts || {})
        .sort((a, b) => parseFloat(a[0]) - parseFloat(b[0]))
        .forEach(([week, count]) => {
          html += `<li>${week} 週：${count} 件</li>`;
        });
      html += `</ul>`;

      statsResult.innerHTML = html;
      attachCloseButton(statsResult, () => { statsResult.innerHTML = ""; });

    } catch(e) {
      statsResult.innerHTML = `<p class="text-danger">エラー: ${e.message}</p>`;
    }
  });



  // --- LLM表示 ---
  llmBtn.addEventListener("click", async () => {
    llmResult.innerHTML = "<p>読み込み中...</p>";
    try {
      const res = await fetch("/api/llm");
      const d = await res.json();
      llmResult.textContent = d.answer ?? "(回答なし)";
      attachCloseButton(llmResult, () => { llmResult.innerHTML = ""; });

    } catch (e) {
      llmResult.innerHTML = `<p class="text-danger">エラー: ${e.message}</p>`;

    }
  });
});
