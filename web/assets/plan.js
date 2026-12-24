// 学習計画のページ：済んだ日の記録（この端末の中だけに残る）と、今日の英文の音声
document.addEventListener("DOMContentLoaded", () => {
  const box = document.querySelector(".plan"); if (!box) return;
  const ja = document.documentElement.lang === "ja", days = [...box.querySelectorAll("li[data-d]")], bar = document.querySelector(".plan-now");
  let done = new Set(); try { done = new Set(JSON.parse(localStorage.getItem("plan") || "[]")); } catch (e) {}
  const show = () => {
    days.forEach(d => d.querySelector("input").checked = done.has(+d.dataset.d));
    const next = days.find(d => !done.has(+d.dataset.d)), n = days.filter(d => done.has(+d.dataset.d)).length;
    bar.querySelector("progress").value = n; bar.querySelector("output").textContent = ja ? `${n} / ${days.length} 日` : `${n} / ${days.length} days`;
    const a = bar.querySelector("a"); a.hidden = !next; if (next) { a.href = "#" + next.id; a.textContent = ja ? `${next.dataset.d} 日目へ` : `Go to day ${next.dataset.d}`; }
    days.forEach(d => d.classList.toggle("next", d === next));
  };
  box.addEventListener("change", e => {
    const d = +e.target.closest("li").dataset.d; e.target.checked ? done.add(d) : done.delete(d);
    try { localStorage.setItem("plan", JSON.stringify([...done])); } catch (_) {} show();
  });
  const msg = bar.querySelector("p");
  if (enVoice.ios) {
    const alt = document.createElement("button"); alt.type = "button";
    alt.textContent = "無音のとき"; alt.hidden = true;
    alt.style.cssText = "padding:6px 10px;border:1px solid currentColor;border-radius:6px";
    bar.append(alt);
    alt.onclick = () => enVoice.fallback(alt.dataset.sentence);
    box.addEventListener("click", e => {
      const b = e.target.closest(".en button"); if (!b) return;
      alt.dataset.sentence = b.parentElement.querySelector("[lang=en]").textContent;
      alt.hidden = false;
    });
  }
  box.addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return; msg.textContent = "";
    enVoice.speak(b.parentElement.querySelector("[lang=en]").textContent, { rate: .85, host: bar, fail: t => { msg.textContent = t; } });
  });
  show(); bar.hidden = false;
});
