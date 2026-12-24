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
  const synth = window.speechSynthesis; if (synth) synth.getVoices();
  box.addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return;
    const v = synth ? synth.getVoices().filter(x => /^en/i.test(x.lang)) : [], msg = bar.querySelector("p");
    if (!v.length) { msg.textContent = ja ? "この端末には英語の声が入っていません。OS の設定で追加してください。" : "No English voice is installed on this device."; msg.scrollIntoView({ block: "center" }); return; }
    let keep = null; try { keep = localStorage.getItem("voice"); } catch (_) {}
    synth.cancel(); const u = new SpeechSynthesisUtterance(b.parentElement.querySelector("[lang=en]").textContent);
    u.voice = v.find(x => x.name === keep) || v.find(x => /natural/i.test(x.name) && /US/.test(x.lang)) || v.find(x => /US/.test(x.lang)) || v[0]; u.lang = u.voice.lang; u.rate = .85; synth.speak(u);
  });
  show(); bar.hidden = false;
});
