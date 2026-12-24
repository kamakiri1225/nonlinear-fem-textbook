// 右上の「日本語 / English」：同じ章・同じ節の、もう一方の言葉のページへ移る
document.addEventListener("DOMContentLoaded", () => {
  const links = [...document.querySelectorAll(".lang-switch a")];
  if (links.length < 2) return;
  const root = p => new URL(p, location.origin).pathname;
  const ja = root(links[0].getAttribute("href")), en = root(links[1].getAttribute("href"));
  const isEn = document.documentElement.lang === "en", here = isEn ? en : ja;
  if (!location.pathname.startsWith(here)) return;               // 手元のファイルを直接開いたとき
  const page = location.pathname.slice(here.length);
  if (document.querySelector(".lang-switch[data-no-en]")) return;  // 英語版がまだないページ
  const other = links[isEn ? 0 : 1], base = isEn ? ja : en;
  other.href = base + page;
  other.addEventListener("click", () => {                        // 今読んでいる見出しの番号（8.4 など）を渡す
    const h = [...document.querySelectorAll("article h2[id]")].filter(e => e.getBoundingClientRect().top < 160).pop();
    const no = h && h.textContent.trim().match(/^\d+\.\d+/);
    try { no ? sessionStorage.setItem("sec", no[0]) : sessionStorage.removeItem("sec"); } catch (e) {}
  });
  try {
    const no = sessionStorage.getItem("sec"); sessionStorage.removeItem("sec");
    const h = no && [...document.querySelectorAll("article h2[id]")].find(e => e.textContent.trim().startsWith(no + " "));
    if (h) addEventListener("load", () => h.scrollIntoView());
  } catch (e) {}
});
