// 英語のページの音声。ブラウザの読み上げ機能で 1 文ずつ読み、読んでいる文に色を付ける
document.addEventListener("DOMContentLoaded", () => {
  const open = document.querySelector(".audio-open"), art = document.querySelector("article");
  if (!open || !art || !("speechSynthesis" in window)) return;
  open.hidden = false;

  // ---- 式を言葉にする ----
  const words = { times: " times ", cdot: " times ", pm: " plus or minus ", le: " is at most ", leq: " is at most ", ge: " is at least ", geq: " is at least ",
    approx: " is about ", ne: " is not equal to ", neq: " is not equal to ", infty: " infinity ", partial: " partial ", Delta: " delta ", delta: " delta ", to: " to ", circ: " degrees ", sum: " the sum of ", int: " the integral of ", quad: ", ", qquad: ", " };
  function say(tex) {
    let s = tex.replace(/^\\[([]|\\[)\]]$/g, "");
    if (s.length > 70 || /\\begin|\\\\|\\int|\\sum/.test(s)) return " the formula ";
    s = s.replace(/\\(text|mathrm|mathbf|boldsymbol|hat|bar|tilde|dot|ddot)\s*(\{([^{}]*)\}|(\\?\w+))/g, (m, a, b, c, d) => " " + (c ?? d) + (a === "bar" ? " bar" : a === "hat" ? " hat" : a === "dot" ? " dot" : a === "ddot" ? " double dot" : "") + " ");
    for (let i = 0; i < 3; i++) s = s.replace(/\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}/g, " $1 over $2 ").replace(/\\sqrt\s*\{([^{}]*)\}/g, " the square root of $1 ");
    s = s.replace(/\^\{?\\circ\}?/g, " degrees ").replace(/\^\{?2\}?(?!\d)/g, " squared ").replace(/\^\{?3\}?(?!\d)/g, " cubed ").replace(/\^\{?T\}?/g, " transpose ").replace(/\^\{([^{}]*)\}|\^(\w)/g, (m, a, b) => " to the power " + (a ?? b) + " ")
      .replace(/_\{([^{}]*)\}|_(\w)/g, (m, a, b) => " " + (a ?? b) + " ").replace(/\\([A-Za-z]+)/g, (m, w) => words[w] ?? " " + w.replace(/^var/, "") + " ").replace(/\\[,;:! ]/g, " ")
      .replace(/=/g, " equals ").replace(/\+/g, " plus ").replace(/(^|[\s(=])-/g, "$1 minus ").replace(/-/g, " minus ").replace(/</g, " is less than ").replace(/>/g, " is greater than ").replace(/\//g, " over ").replace(/[{}\\|]/g, " ");
    return " " + s.replace(/\s+/g, " ").trim() + " ";
  }
  const units = t => t.replace(/\bmm\b/g, "millimeters").replace(/\bkN\b/g, "kilonewtons").replace(/\bMPa\b/g, "megapascals").replace(/\bGPa\b/g, "gigapascals").replace(/(\d) N\b/g, "$1 newtons").replace(/\bHz\b/g, "hertz")
    .replace(/°C|℃/g, " degrees Celsius").replace(/µm|μm/g, "micrometers").replace(/ × /g, " by ").replace(/[→]/g, " to ").replace(/FrontISTR/g, "Front Eye Star").replace(/ParaView/g, "Para View").replace(/[_`]/g, " ");
  // 先に、数式の元の書き方を覚えておく（あとで MathJax が置きかえる）
  art.querySelectorAll(".arithmatex").forEach(e => { e.dataset.say = say(e.textContent.trim()); });

  // ---- 本文を 1 文ずつに分ける ----
  const cut = t => window.Intl && Intl.Segmenter ? [...new Intl.Segmenter("en", { granularity: "sentence" }).segment(t)].map(x => [x.index, x.segment]) : [[0, t]];
  // 長い文は、声によって途中で切れることがあるので、区切りのよい所で分ける
  const short = ([i, s]) => { const o = []; while (s.length > 200) { const c = [...s.slice(60, 180).matchAll(/[,;:] /g)].pop(); if (!c) break; const k = 60 + c.index + 2; o.push([i, s.slice(0, k)]); i += k; s = s.slice(k); } return [...o, [i, s]]; };
  const list = [];
  art.querySelectorAll("h1,h2,h3,h4,p,li,summary").forEach(b => {
    if (b.closest("pre,table,.chapters,.no-audio") || b.querySelector("p") || b.closest("p,h1,h2,h3,h4") !== b && b.closest("p")) return;
    let text = ""; const map = [];                                // 文字の位置 → 画面の場所
    (function walk(n) {
      if (n.nodeType === 3) { map.push([text.length, n, 0]); text += n.data; return; }
      if (n.nodeType !== 1 || n.matches(".headerlink,ul,ol,img,svg,script")) return;
      if (n.matches(".arithmatex")) { map.push([text.length, n, 1]); text += n.dataset.say; return; }
      n.childNodes.forEach(walk);
    })(b);
    if (!text.trim() || /^\s*Labels in the figure/.test(text)) return;
    for (const [i, s] of cut(text).flatMap(short)) if (/[A-Za-z]/.test(s)) list.push({ el: b, s: units(s.replace(/\s+/g, " ").trim()), a: i, b: i + s.trimEnd().length, map });
  });
  if (!list.length) return;

  // ---- 読んでいる文に色を付ける ----
  function range(it) {
    const at = (p, end) => { let k = it.map.findLastIndex(m => end ? m[0] < p : m[0] <= p); return [it.map[Math.max(k, 0)], p]; };
    const r = document.createRange(), [s, p] = at(it.a), [e, q] = at(it.b, true);
    s[2] ? r.setStartBefore(s[1]) : r.setStart(s[1], Math.min(p - s[0], s[1].length));
    e[2] ? r.setEndAfter(e[1]) : r.setEnd(e[1], Math.min(q - e[0], e[1].length));
    return r;
  }
  function mark(it) {
    document.querySelectorAll(".audio-now").forEach(e => e.classList.remove("audio-now"));
    if (window.CSS && CSS.highlights) CSS.highlights.delete("audio");
    if (!it) return;
    try { if (!(window.CSS && CSS.highlights)) throw 0; CSS.highlights.set("audio", new Highlight(range(it))); } catch (e) { it.el.classList.add("audio-now"); }
    const d = it.el.closest("details"); if (d) d.open = true;
    const q = it.el.getBoundingClientRect(); if (q.top < 90 || q.bottom > innerHeight - 130) it.el.scrollIntoView({ block: "center", behavior: "smooth" });
  }

  // ---- 操作の帯 ----
  const bar = document.createElement("div"); bar.className = "audio-bar"; bar.hidden = true; bar.setAttribute("role", "region"); bar.setAttribute("aria-label", "Audio player / 音声");
  bar.innerHTML = `<button data-a="prev" title="Previous sentence / 前の文" aria-label="Previous sentence">⏮</button><button data-a="play" class="main" aria-label="Play or pause">▶ Play</button><button data-a="next" title="Next sentence / 次の文" aria-label="Next sentence">⏭</button>
    <label><input type="checkbox"> Repeat<span lang="ja">（同じ文をくり返す）</span></label><label>Speed <select data-s="rate"><option value="0.6">0.6×</option><option value="0.8">0.8×</option><option value="1" selected>1.0×</option><option value="1.2">1.2×</option></select></label>
    <label class="voice">Voice <select data-s="voice"></select></label><button data-a="close" title="Close / 閉じる" aria-label="Close">✕</button><p class="audio-msg" role="status">Click a sentence to start there. <span lang="ja">読みたい文を押すと、そこから読みます。</span></p>`;
  document.body.append(bar);
  const $ = q => bar.querySelector(q), synth = speechSynthesis, rate = $("[data-s=rate]"), vs = $("[data-s=voice]"), msg = $(".audio-msg"); let i = 0, on = false, turn = 0, voices = [];
  const keep = (k, v) => { try { return v === undefined ? localStorage.getItem(k) : localStorage.setItem(k, v); } catch (e) { return null; } };
  function loadVoices() {
    const score = v => (/natural|premium|enhanced/i.test(v.name) ? 4 : 0) + (/google|samantha|aria|jenny/i.test(v.name) ? 2 : 0) + (v.lang.replace("_", "-") === "en-US" ? 1 : 0);
    voices = synth.getVoices().filter(v => /^en/i.test(v.lang)).sort((a, b) => score(b) - score(a));
    vs.replaceChildren(...voices.map((v, k) => new Option(v.name.replace(/^Microsoft |^Google /, "").slice(0, 34), k)));
    const k = voices.findIndex(v => v.name === keep("voice")); if (k > 0) vs.value = k;
  }
  loadVoices(); synth.addEventListener?.("voiceschanged", loadVoices);
  if (keep("rate")) rate.value = keep("rate"); if (!rate.value) rate.value = "1";
  function show() { $("[data-a=play]").textContent = on ? "⏸ Pause" : "▶ Play"; }
  function speak() {
    const me = ++turn; synth.cancel(); mark(list[i]); if (!on) return;
    if (!voices.length) { loadVoices(); if (!voices.length) { msg.hidden = false; msg.textContent = "この端末には英語の声が入っていません。OS の設定で英語の音声を追加してください。 / No English voice is installed."; on = false; show(); return; } }
    msg.hidden = true;
    const u = new SpeechSynthesisUtterance(list[i].s); u.voice = voices[vs.value || 0]; u.lang = u.voice.lang; u.rate = +rate.value;
    const next = () => { if (me !== turn || !on || done) return; done = true; clearInterval(watch); if (!$("input").checked) { if (i + 1 >= list.length) { on = false; show(); return; } i++; } setTimeout(() => me === turn && on && speak(), 250); };
    let done = false, quiet = 0;                                   // 終わりの合図が来ない声のための見張り
    const watch = setInterval(() => { if (me !== turn || !on) return clearInterval(watch); quiet = synth.speaking || synth.pending ? 0 : quiet + 1; if (quiet > 3) next(); }, 500);
    u.onend = next;
    u.onerror = e => { if (me === turn && !/cancel|interrupt/.test(e.error)) { on = false; show(); msg.hidden = false; msg.textContent = "音声を再生できませんでした（" + e.error + "）。Voice を変えてみてください。"; } };
    synth.speak(u);
  }
  const go = k => { i = Math.max(0, Math.min(list.length - 1, k)); speak(); };
  open.addEventListener("click", () => { bar.hidden = false; document.body.classList.add("audio-on"); if (!on) { const k = list.findIndex(x => x.el.getBoundingClientRect().bottom > 100); i = Math.max(k, 0); on = true; show(); speak(); } });
  bar.addEventListener("click", e => {
    const a = e.target.dataset.a;
    if (a === "play") { on = !on; show(); on ? speak() : (turn++, synth.cancel()); }
    if (a === "prev") go(i - 1); if (a === "next") go(i + 1);
    if (a === "close") { on = false; turn++; synth.cancel(); mark(); show(); bar.hidden = true; document.body.classList.remove("audio-on"); }
  });
  rate.addEventListener("change", () => { keep("rate", rate.value); if (on) speak(); });
  vs.addEventListener("change", () => { keep("voice", voices[vs.value].name); if (on) speak(); });
  art.addEventListener("click", e => {
    if (bar.hidden || e.target.closest("a,button,summary,pre")) return;
    const its = list.map((x, k) => [x, k]).filter(([x]) => x.el.contains(e.target)); if (!its.length) return;
    const hit = its.find(([x]) => { try { return [...range(x).getClientRects()].some(r => e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top - 3 && e.clientY <= r.bottom + 3); } catch (_) { return false; } });
    on = true; show(); go((hit || its[0])[1]);
  });
  addEventListener("pagehide", () => synth.cancel());
  window.__audio = { list, range };                              // 点検用
});
