// 英語の読み上げ。声の一覧を返さない端末でも、言語だけを指定して読ませる（録音は使わない。文を直せば、読む内容も変わる）
window.enVoice = (() => {
  const synth = window.speechSynthesis, ja = document.documentElement.lang === "ja", ios = /iP(hone|ad|od)/.test(navigator.userAgent) || (/Mac/.test(navigator.userAgent) && navigator.maxTouchPoints > 1);
  const url = location.href.split("#")[0], keep = (k, v) => { try { return v === undefined ? localStorage.getItem(k) : localStorage.setItem(k, v); } catch (e) { return null; } };
  const say = (a, b) => ja ? a : b + "　" + a;
  const help = {
    none: say(`このアプリの中の画面では、読み上げが使えません。${ios ? "Safari" : "Chrome"} で開いてください：${url}`, `This in-app screen cannot read aloud. Open the page in ${ios ? "Safari" : "Chrome"}.`),
    silent: ios ? say("音が出ないときは、本体の横のスイッチ（消音モード）を切り、音量を上げてから、もう一度押してください。", "No sound? Turn off silent mode, turn up the volume, and tap again.")
      : say("音が出ないときは、メディアの音量を上げてください。それでも出なければ、端末の設定で「テキスト読み上げ」を探し、英語の音声データを入れてください。", "No sound? Turn up the media volume. If it stays silent, install English voice data in the text-to-speech settings."),
  };
  const score = v => (/natural|premium|enhanced/i.test(v.name) ? 4 : 0) + (/google|samantha|aria|jenny/i.test(v.name) ? 2 : 0) + (/^en[-_]US/i.test(v.lang) ? 1 : 0);
  const list = () => synth ? synth.getVoices().filter(v => /^en/i.test(v.lang)).sort((a, b) => score(b) - score(a)) : [];
  if (synth) synth.getVoices();                                   // 早めに呼ぶと、押したときに一覧がそろう
  // iPhone は、消音モードだと読み上げも消す。「再生」の音として扱わせるため、読む直前に、無音の短い音を鳴らす
  let quiet = null;
  function wake() {
    if (!ios) return;
    try { if (navigator.audioSession) navigator.audioSession.type = "playback"; } catch (e) {}
    try {
      if (!quiet) {
        const n = 400, b = new Uint8Array(44 + n).fill(128), d = new DataView(b.buffer), t = (i, s) => [...s].forEach((c, k) => { b[i + k] = c.charCodeAt(0); });
        t(0, "RIFF"); d.setUint32(4, 36 + n, true); t(8, "WAVEfmt "); d.setUint32(16, 16, true); d.setUint16(20, 1, true); d.setUint16(22, 1, true); d.setUint32(24, 8000, true); d.setUint32(28, 8000, true); d.setUint16(32, 1, true); d.setUint16(34, 8, true); t(36, "data"); d.setUint32(40, n, true);
        quiet = new Audio(URL.createObjectURL(new Blob([b], { type: "audio/wav" }))); quiet.setAttribute("playsinline", "");
      }
      quiet.currentTime = 0; const p = quiet.play(); if (p) p.catch(() => {});
    } catch (e) {}
  }
  let live = null, timer = 0, cut = 0;                                      // live：読み終わる前に片づけられないように持っておく
  function speak(text, { rate = 1, voice, end = () => {}, fail = () => {} } = {}) {
    if (!synth || !window.SpeechSynthesisUtterance) { fail(help.none); return; }
    clearTimeout(timer); wake(); if (synth.speaking || synth.pending) { synth.cancel(); cut = Date.now(); } if (synth.paused) synth.resume();
    const wait = cut + 150 - Date.now();
    const v = voice || list().find(x => x.name === keep("voice")) || list()[0], u = live = new SpeechSynthesisUtterance(text); let started = false;
    if (v) u.voice = v; u.lang = v ? v.lang.replace("_", "-") : "en-US"; u.rate = rate;
    u.onstart = () => { started = true; }; u.onend = () => { if (live === u) end(); };
    u.onerror = e => { if (live === u && !/cancel|interrupt/.test(e.error)) fail(help.silent + `（${e.error}）`); };
    const go = () => { if (live !== u) return; synth.speak(u); timer = setTimeout(() => { if (live === u && !started) fail(help.silent); }, 4000); };
    wait > 0 ? setTimeout(go, wait) : go();                             // 止めた直後に読ませると、音が出ない端末がある。初回は、押した瞬間に読む（iPhone の決まり）
  }
  const stop = () => { live = null; clearTimeout(timer); if (synth && (synth.speaking || synth.pending)) { synth.cancel(); cut = Date.now(); } };
  addEventListener("pagehide", stop);
  return { ok: !!(synth && window.SpeechSynthesisUtterance), ios, help, list, speak, stop, keep };
})();
