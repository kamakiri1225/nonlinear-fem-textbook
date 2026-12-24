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
  const list = () => {
    try {
      const voices = synth.getVoices().filter(v => /^en/i.test(v.lang));
      return voices.sort((a,b) => Number(b.localService)-Number(a.localService) || score(b)-score(a));
    } catch (_) { return []; }
  };
  list();
  // iOS: do not start a competing media clip for every sentence.
  // Leave voice unset in Auto mode. A selected voice is always an explicit choice.
  const workerURL = new URL("reader-worker.js?v=passage1", document.currentScript.src);
  let worker, player, status, mediaURL, seq=0, timeout;
  function clearPlayer() {
    seq++; clearTimeout(timeout);
    if (player) {
      player.ontimeupdate = player.onended = player.onerror = player.onplaying = null;
      player.pause(); player.removeAttribute("src"); player.load(); player.hidden=true;
      status.textContent="";
    }
    if (mediaURL) URL.revokeObjectURL(mediaURL);
    mediaURL=null;
  }
  function media(text,rate,host,end,fail,progress) {
    const id=seq;
    if (!player) {
      player=document.createElement("audio"); player.controls=true;
      player.setAttribute("playsinline",""); player.setAttribute("aria-label","English audio");
      player.style.cssText="width:100%;max-width:420px;height:42px;";
      status=document.createElement("small");status.setAttribute("role","status");
      status.style.cssText="flex-basis:100%;text-align:center;font-size:14px";
    }
    host.append(status,player);
    status.textContent="英語音声を準備中… 初回のみ約5.7 MB";
    player.hidden=true;
    const bad=()=>{
      if (id!==seq) return;
      if (worker) worker.terminate();
      worker=null; clearPlayer();
      fail("音声を準備できません。通信を確認し、再度お試しください。");
    };
    try {
      if (!worker) worker=new Worker(workerURL.href);
      timeout=setTimeout(bad,30000);
      worker.onerror=bad;
      worker.onmessage=({data})=>{
        if (data.id!==id || seq!==id) return;
        clearTimeout(timeout);
        if (data.error) return bad();
        mediaURL=URL.createObjectURL(new Blob([data.bytes],{type:"audio/wav"}));
        player.src=mediaURL; player.hidden=false;
        status.textContent="下の ▶ をタップして再生";
        player.onplaying=()=>{status.textContent="英文を再生中";};
        player.ontimeupdate=()=>{
          if (seq!==id || !progress || !data.offsets) return;
          let k=0;
          while (k+1<data.offsets.length && player.currentTime>=data.offsets[k+1]) k++;
          progress(k);
        };
        player.onerror=bad;
        player.onended=()=>{if (id===seq) {status.textContent="再生終了";end();}};
        player.play().catch(()=>{if(id===seq) status.textContent="下の ▶ をタップして再生";});
      };
      worker.postMessage({id,text,rate});
    } catch (_) { bad(); }
  }
  let live = null, timer = 0;
  function stop() {
    clearPlayer();
    live = null; clearTimeout(timer);
    if (synth && (synth.speaking || synth.pending || synth.paused)) synth.cancel();
  }
  function speak(text, { rate = 1, voice, host, progress, useMedia = ios, end = () => {}, fail = () => {} } = {}) {
    stop();
    if (host && useMedia) return media(text,rate,host,end,fail,progress);
    if (!synth || !window.SpeechSynthesisUtterance) { fail(help.none); return; }
    try { if (ios && navigator.audioSession) navigator.audioSession.type = "playback"; } catch (_) {}
    const u = live = new SpeechSynthesisUtterance(text);
    const finish = cb => { if (live !== u) return; live = null; clearTimeout(timer); cb(); };
    try {
      if (synth.paused) synth.resume();
      if (voice) u.voice = voice;
      u.lang = voice ? voice.lang.replace("_", "-") : "en-US";
      u.volume = 1; u.rate = rate;
      u.onstart = () => { if (live === u) clearTimeout(timer); };
      u.onend = () => finish(end);
      u.onerror = e => finish(() => fail(help.silent + " (" + e.error + ")"));
      timer = setTimeout(() => finish(() => { synth.cancel(); fail(help.silent); }), 6000);
      synth.speak(u);
    } catch (_) { finish(() => fail(help.silent)); }
  }
  // Independent of browser speech: iOS can speak a selected passage through Accessibility.
  function fallback(text) {
    stop();
    const panel = document.createElement("dialog");
    panel.style.cssText = "position:fixed;inset:0;margin:auto;width:min(92vw,32rem);max-height:80%;overflow:auto;padding:18px;border:1px solid #789;border-radius:14px;background:white;color:#162e42;font:16px/1.55 system-ui;z-index:99999";
    panel.innerHTML = '<strong>iPhoneの「読み上げ」を使う</strong><p>下の英文を長押し →「すべてを選択」→「読み上げ」。項目がなければ「設定」→「アクセシビリティ」で「選択項目の読み上げ」をオンにしてください。</p><textarea readonly lang="en" aria-label="English text" style="display:block;width:100%;height:26vh;user-select:text;-webkit-user-select:text;font:17px/1.5 system-ui;border:1px solid #789;padding:8px"></textarea><p>音量と、コントロールセンターの出力先も確認してください。</p><button type="button">英文を選択</button> <button type="button">閉じる</button>';
    const field = panel.querySelector("textarea"); field.value = text;
    const [select,close] = panel.querySelectorAll("button");
    for (const b of [select,close]) b.style.cssText="padding:10px 14px;background:#124977;color:white;border-radius:8px";
    select.onclick = () => { field.focus(); field.select(); field.setSelectionRange(0,text.length); };
    close.onclick = () => panel.remove();
    panel.onclose = () => panel.remove();
    document.body.append(panel);
    if (panel.showModal) panel.showModal(); else panel.setAttribute("open","");
  }
  addEventListener("pagehide", stop);
  return { passages: true, ok: !!(synth && window.SpeechSynthesisUtterance), ios, help, list, speak, stop, keep, fallback };
})();
