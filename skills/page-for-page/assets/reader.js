// The reading page. The text is plain HTML and can be read without this script;
// the script adds one thing: what is chosen on one side lights up on the other.
//
// tied[i] belongs to the i-th .row and lists its sentences:
//   [[start, end] in the original, [start, end] in the translation, links]
//   a link: [[[start, end], ...] in the original, [[start, end], ...] in the translation]

const $ = q => document.querySelector(q), root = document.documentElement;
const main = $("main"), rows = [...document.querySelectorAll(".row")], shown = rows.filter(r => main.contains(r));
const { tied, title } = JSON.parse($("#tied").textContent);
const LETTER = /[\p{L}\p{N}]/u;
const cell = (row, side) => row.querySelector(`[data-side="${side}"]`);

/* ---------- places in a text ---------- */
/** How many characters of `el` stand before a place in the document. */
function offset(el, node, at) {
  const before = document.createRange();
  before.selectNodeContents(el); before.setEnd(node, at);
  return before.toString().length;
}
/** The characters [a, z) of `el` as a range. */
function stretch(el, a, z) {
  const range = document.createRange(), walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  let n = 0, open = false;
  for (let t; (t = walk.nextNode()); n += t.length) {
    if (!open && a < n + t.length) { range.setStart(t, a - n); open = true }
    if (open && z <= n + t.length) { range.setEnd(t, z - n); return range }
  }
  return null;
}

/* ---------- which words belong together ---------- */
const STOP = /[,;:.!?()\[\]—“”"、。，；：！？（）「」『』《》…]/;
const HELPERS = new Set("is are was were be been being has have had do does did will would shall it they we you i he she who which that there".split(" "));
const ADVERBS = new Set("also often always still even just not only mostly now so really actually very quite super too then more most merely simply never".split(" "));
const TRAILING = new Set(["ja", "zh", "th"]);          // は, が, 的 follow the word they belong to; "the" and "of" go before it
const segmenters = new Map();
function words(text, lang) {
  if (!segmenters.has(lang)) segmenters.set(lang, new Intl.Segmenter(lang, { granularity: "word" }));
  return [...segmenters.get(lang).segment(text)].filter(w => w.isWordLike).map(w => [w.index, w.index + w.segment.length]);
}
/** Words that nobody tied (the, it / は, が) lean on the nearest tied word of their clause: for each link, the words that lean on it. */
function leaning(sentence, side, el) {
  const store = sentence.lean ??= [];
  if (store[side]) return store[side];
  const [a, z] = sentence[side], text = el.textContent.slice(a, z), lang = el.lang, back = TRAILING.has(lang.split("-")[0]), out = sentence[2].map(() => []);
  const tiedWords = sentence[2].flatMap((l, k) => l[side].map(s => [s[0] - a, s[1] - a, k])).sort((p, q) => p[0] - q[0]);
  for (const word of words(text, lang)) {
    let free = [word];                                   // what is left of the word once the tied parts are taken out
    for (const [p, q] of tiedWords) free = free.flatMap(([x, y]) => p < y && q > x ? [[x, p], [q, y]].filter(b => b[1] > b[0]) : [[x, y]]);
    for (const [x, y] of free) {
      const later = tiedWords.filter(t => t[0] >= y), helper = lang.startsWith("en") && HELPERS.has(text.slice(x, y).toLowerCase());
      const ahead = helper && later.find(t => !ADVERBS.has(text.slice(t[0], t[1]).toLowerCase())) || later[0], behind = tiedWords.filter(t => t[1] <= x).at(-1);
      const okAhead = ahead && !STOP.test(text.slice(y, ahead[0])), okBehind = behind && !STOP.test(text.slice(behind[1], x));
      const pick = back ? (okBehind ? behind : okAhead ? ahead : behind ?? ahead) : (okAhead ? ahead : okBehind ? behind : ahead ?? behind);
      if (pick) for (const t of tiedWords) if (t[0] === pick[0] && t[1] === pick[1]) out[t[2]].push([x + a, y + a]);
    }
  }
  return store[side] = out;
}
/** What lights up on the other side when [a, z) is chosen on this one: `strong` for the words themselves, `faint` for the nearest guess. */
function mirror(sentences, side, a, z, el) {
  const text = el.textContent, other = 1 - side, strong = [], faint = [];
  for (const s of sentences) {
    const [from, to] = s[side], links = s[2];
    let x = Math.max(a, from), y = Math.min(z, to);
    while (x < y && !LETTER.test(text[x])) x++;
    while (x < y && !LETTER.test(text[y - 1])) y--;
    if (x >= y) continue;
    if (!LETTER.test(text.slice(from, x)) && !LETTER.test(text.slice(y, to))) { strong.push([...s[other]]); continue }        // the whole sentence
    if (!links.length) { faint.push([...s[other]]); continue }                                                               // its words are not tied
    const hit = links.filter(l => l[side].some(([p, q]) => p < y && q > x));
    if (!hit.length) { leaning(s, side, el).forEach((list, k) => { if (list.some(([p, q]) => p < y && q > x)) faint.push(...links[k][other]) }); continue }
    // pieces that follow each other light up as one, unless a word that was not chosen stands between them
    const rest = links.filter(l => !hit.includes(l)).flatMap(l => l[other]), out = [];
    for (const piece of hit.flatMap(l => l[other]).sort((p, q) => p[0] - q[0])) {
      const last = out.at(-1);
      if (last && !rest.some(r => r[0] < piece[0] && r[1] > last[1])) last[1] = Math.max(last[1], piece[1]); else out.push([...piece]);
    }
    strong.push(...out);
  }
  const joined = [];
  for (const s of strong) if (joined.length && s[0] - joined.at(-1)[1] <= 1) joined.at(-1)[1] = s[1]; else joined.push(s);
  return { strong: joined, faint };
}
/** One click takes the word, two the sentence, three the paragraph. */
function around(sentences, side, at, clicks, el) {
  at = [at, at - 1, at + 1].find(k => LETTER.test(el.textContent[k] ?? "")) ?? at;        // beside a word is close enough
  const s = sentences?.find(q => at >= q[side][0] && at < q[side][1]), whole = [0, el.textContent.length];
  if (clicks > 2) return whole;
  if (clicks > 1) return s ? s[side] : whole;
  return s?.[2].flatMap(l => l[side]).find(([a, z]) => at >= a && at < z) ?? words(el.textContent, el.lang).find(([a, z]) => at >= a && at < z);
}

/* ---------- choosing: the browser's own selection, so that copying, looking up and reading aloud work as everywhere ---------- */
let side = 0;                                            // the column the reader is in; the other one is left out of the selection
const enter = s => { side = +s; root.classList.toggle("from-0", !side); root.classList.toggle("from-1", !!side) };
const sideOf = node => (node?.nodeType === 1 ? node : node?.parentElement)?.closest("[data-side]")?.dataset.side;
/** The chosen part of every paragraph on the reader's side. */
function chosen() {
  const s = getSelection();
  if (!s.rangeCount || s.isCollapsed) return [];
  const range = s.getRangeAt(0), out = [];
  if (!range.intersectsNode(main)) return [];
  let i = rows.findIndex(r => range.intersectsNode(r));
  for (; i >= 0 && i < rows.length && range.intersectsNode(rows[i]); i++) {
    const el = cell(rows[i], side); if (!el || !range.intersectsNode(el)) continue;
    const a = el.contains(range.startContainer) ? offset(el, range.startContainer, range.startOffset) : 0, z = el.contains(range.endContainer) ? offset(el, range.endContainer, range.endOffset) : el.textContent.length;
    if (a < z) out.push({ i, el, a, z });
  }
  return out;
}
/** Boxes of light behind the words. (The Highlight API would do this, but Safari paints it wrongly next to a selection.) */
const lamps = [];
function light(el, a, z, kind) {
  const home = el.getBoundingClientRect(), made = [];
  for (const r of stretch(el, a, z)?.getClientRects() ?? []) {
    const lamp = document.createElement("span"); lamp.className = "lit " + kind;
    lamp.style.cssText = `left:${r.left - home.left - el.clientLeft}px;top:${r.top - home.top - el.clientTop}px;width:${r.width}px;height:${r.height}px`;
    el.append(lamp); lamps.push(lamp); made.push(lamp);
  }
  return made;
}
/* ---------- off-screen counterpart peek and first-time hint ---------- */
const UI = {
  en: ["Click or tap a word to highlight its match", "Dismiss", "Jump to match"],
  ja: ["本文の語をクリックかタップすると、対応する語が光ります", "閉じる", "対応箇所へ移動"],
  zh: ["点击或轻触正文词句，高亮对应处", "关闭", "跳转到对应处"],
  "zh-hant": ["點擊或輕觸正文詞句，標示對應處", "關閉", "跳至對應處"],
  es: ["Haz clic en una palabra o tócala para ver su equivalente", "Cerrar", "Ir al equivalente"],
  pt: ["Clique ou toque em uma palavra para ver o equivalente", "Fechar", "Ir para o equivalente"],
  ko: ["본문 단어를 클릭·탭하면 대응 부분이 강조됩니다", "닫기", "대응 위치로 이동"],
  de: ["Wort anklicken oder antippen, um die Entsprechung zu zeigen", "Schließen", "Zur Entsprechung springen"],
  fr: ["Cliquez sur un mot ou touchez-le pour voir son équivalent", "Fermer", "Aller à l’équivalent"],
  it: ["Clicca o tocca una parola per vedere la corrispondenza", "Chiudi", "Vai alla corrispondenza"],
  nl: ["Klik of tik op een woord om de tegenhanger te markeren", "Sluiten", "Ga naar tegenhanger"],
  ru: ["Нажмите на слово, чтобы подсветить соответствие", "Закрыть", "Перейти к соответствию"],
};
const uiLang = (l => { const s = (l || "en").toLowerCase().replace(/_/g, "-"); return /^zh-(?:hant|tw|hk|mo)\b/.test(s) ? "zh-hant" : s.split("-")[0] })(root.lang);
const ui = UI[uiLang] ?? UI.en;
const headerEl = $("header");
const peek = document.createElement("button");
peek.type = "button"; peek.id = "peek"; peek.hidden = true;
const peekDir = document.createElement("span"); peekDir.className = "peek-dir"; peekDir.setAttribute("aria-hidden", "true");
const peekText = document.createElement("span"); peekText.className = "peek-text"; peekText.dir = "auto";
peek.append(peekDir, peekText);
document.body.append(peek);
let tip = null, peekData = null, peekSaved = null, peekHold = false, peekHoldTimer = 0, peekDue = 0;
function dismissTip() {
  if (!tip) return;
  tip.remove(); tip = null;
  kept.set("page-for-page/hint", 1);
}
function hidePeek() { peek.hidden = true; peek.removeAttribute("data-edge"); peek.style.top = "" }
function rectsOf(els) {
  const out = [];
  for (const el of els) { const r = el.getBoundingClientRect(); if (r.width > 0 && r.height > 0) out.push(r) }
  return out;
}
function viewBounds() { return [Math.max(0, headerEl?.getBoundingClientRect().bottom ?? 0), innerHeight] }
function syncPeek(rebuild = false) {
  if (main.hidden || !peekData || !peekData.other.length || !peekData.items.length) { hidePeek(); return }
  const [vTop, vBot] = viewBounds();
  if (vBot - vTop < 60) { hidePeek(); return }
  const ownR = rectsOf(peekData.own), otherR = rectsOf(peekData.other);
  if (!ownR.length || !otherR.length) { hidePeek(); return }
  if (!ownR.some(r => Math.min(r.bottom, vBot) - Math.max(r.top, vTop) > 2)) { hidePeek(); return }
  if (otherR.some(r => Math.min(r.bottom, vBot) - Math.max(r.top, vTop) >= Math.min(r.height, 24) * .75)) { hidePeek(); return }
  const oTop = Math.min(...otherR.map(r => r.top)), oBot = Math.max(...otherR.map(r => r.bottom));
  const uTop = Math.min(...ownR.map(r => r.top)), uBot = Math.max(...ownR.map(r => r.bottom));
  const dir = oBot <= vTop + 4 ? -1 : oTop >= vBot - 4 ? 1 : (oTop + oBot) / 2 < (vTop + vBot) / 2 ? -1 : 1;
  peekDir.textContent = dir < 0 ? "↑" : "↓";
  if (rebuild) {
    peekText.lang = peekData.lang || root.lang;
    peekText.dir = peekData.dir || "auto";
    peekText.replaceChildren();
    let chars = 0;
    peekData.items.forEach((it, idx) => {
      if (chars >= 400) return;
      if (idx) { const sep = document.createElement("span"); sep.className = "peek-sep"; sep.textContent = " … "; peekText.append(sep); chars += 3 }
      const sp = document.createElement("span"); sp.className = it.faint ? "peek-mark faint" : "peek-mark";
      const txt = it.text.slice(0, 400 - chars); sp.textContent = txt; chars += txt.length;
      peekText.append(sp);
    });
    peek.setAttribute("aria-label", `${ui[2]}: ${peekData.items.map(it => it.text).join(" … ").slice(0, 200)}`);
  }
  let edge = dir < 0 ? "top" : "bottom";
  peek.dataset.edge = edge;
  peek.style.top = edge === "top" ? Math.round(vTop + 8) + "px" : "";
  peek.hidden = false;
  const ph = peek.offsetHeight || 44, topEnd = vTop + 8 + ph + 8, botStart = vBot - 12 - ph - 8;
  const hitsBot = uBot > botStart && uTop < vBot, hitsTop = uTop < topEnd && uBot > vTop;
  if (edge === "bottom" && hitsBot && !hitsTop) edge = "top";
  else if (edge === "top" && hitsTop && !hitsBot) edge = "bottom";
  peek.dataset.edge = edge;
  peek.style.top = edge === "top" ? Math.round(vTop + 8) + "px" : "";
}
function jumpPeek() {
  clearTimeout(peekHoldTimer); peekHold = false;
  const data = peekData ?? peekSaved; peekSaved = null;
  if (!data || main.hidden) { hidePeek(); return }
  const s = getSelection();
  if (data.sel && (!s.rangeCount || s.isCollapsed)) {
    const { aEl, a, zEl, z } = data.sel;
    const rA = aEl === zEl ? stretch(aEl, a, z) : stretch(aEl, a, aEl.textContent.length);
    const rZ = aEl === zEl ? rA : stretch(zEl, 0, z);
    if (rA && rZ) s.setBaseAndExtent(rA.startContainer, rA.startOffset, rZ.endContainer, rZ.endOffset);
  }
  const [vTop, vBot] = viewBounds(), pad = 24, safeTop = vTop + pad, safeBot = vBot - pad, safeH = Math.max(40, safeBot - safeTop);
  const otherR = data.other.some(el => el.isConnected) ? rectsOf(data.other) : data.otherRanges.flatMap(g => [...stretch(g.el, g.a, g.z)?.getClientRects() ?? []]).filter(r => r.width > 0 && r.height > 0);
  const ownR = data.own.some(el => el.isConnected) ? rectsOf(data.own) : (data.sel ? [...stretch(data.sel.aEl, data.sel.a, data.sel.aEl === data.sel.zEl ? data.sel.z : data.sel.aEl.textContent.length)?.getClientRects() ?? []] : []).filter(r => r.width > 0 && r.height > 0);
  if (!otherR.length) return;
  const oTop = Math.min(...otherR.map(r => r.top)), oBot = Math.max(...otherR.map(r => r.bottom));
  let dy;
  if (ownR.length) {
    const uTop = Math.min(...ownR.map(r => r.top)), uBot = Math.max(...ownR.map(r => r.bottom));
    if (Math.max(uBot, oBot) - Math.min(uTop, oTop) <= safeH) {
      dy = oBot > safeBot ? oBot - safeBot : oTop < safeTop ? oTop - safeTop : 0;
      if (uTop - dy < safeTop) dy = uTop - safeTop;
      if (uBot - dy > safeBot) dy = uBot - safeBot;
    } else {
      dy = oBot - oTop <= safeH ? (oTop + oBot) / 2 - (safeTop + safeBot) / 2 : oTop - safeTop;
    }
  } else {
    dy = oBot - oTop <= safeH ? (oTop + oBot) / 2 - (safeTop + safeBot) / 2 : oTop - safeTop;
  }
  if (Math.abs(dy) > 1) scrollBy({ top: dy, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
}
peek.addEventListener("pointerdown", () => {
  peekHold = true; clearTimeout(peekHoldTimer);
  if (peekData) peekSaved = peekData;
  peekHoldTimer = setTimeout(() => { if (peekHold) { peekHold = false; repaint() } }, 400);
});
peek.addEventListener("mousedown", e => e.preventDefault());
peek.addEventListener("click", jumpPeek);

/** Tells a screen reader what has lit up. */
const say = list => { if (list.length) dismissTip(); const text = list.slice(0, 40).join(" … ").slice(0, 600); if ($("#answer").textContent !== text) $("#answer").textContent = text };
let far = false;                                         // more is chosen than is lit: the rest follows as the page is scrolled
function paint() {
  if (main.hidden) { peekData = null; hidePeek(); return }
  const list = chosen(), told = [], work = [], items = [], otherRanges = []; far = false;
  let otherLang = "", otherDir = "auto";
  if (list.length) dismissTip();
  for (const c of list) {
    const r = rows[c.i].getBoundingClientRect(); if (r.bottom < -innerHeight || r.top > 2 * innerHeight) { far = true; continue }
    const there = tied[c.i] && cell(rows[c.i], 1 - side), m = there && mirror(tied[c.i], side, c.a, c.z, c.el);
    work.push([c.el, c.a, c.z, "own"]);
    if (m) {
      if (!otherLang && there.lang) otherLang = there.lang;
      if (there.dir) otherDir = there.dir;
      for (const s of m.strong) {
        const t = there.textContent.slice(...s);
        work.push([there, ...s, "other"]); told.push(t); otherRanges.push({ el: there, a: s[0], z: s[1] });
        if (t.trim() && items.length < 40) items.push({ text: t, faint: false });
      }
      for (const s of m.faint) {
        const t = there.textContent.slice(...s);
        work.push([there, ...s, "faint"]); otherRanges.push({ el: there, a: s[0], z: s[1] });
        if (t.trim() && items.length < 40) items.push({ text: t, faint: true });
      }
    }
  }
  for (const lamp of lamps.splice(0)) lamp.remove();
  const ownLamps = [], otherLamps = [];
  for (const w of work) (w[3] === "own" ? ownLamps : otherLamps).push(...light(...w));
  say(told);
  if (otherLamps.length && items.length) {
    peekData = { own: ownLamps, other: otherLamps, otherRanges, items, lang: otherLang, dir: otherDir, sel: { aEl: list[0].el, a: list[0].a, zEl: list.at(-1).el, z: list.at(-1).z } };
    syncPeek(true);
  } else {
    peekData = null;
    if (!peekHold) hidePeek();
  }
}
let due = 0;
const repaint = () => { due ||= requestAnimationFrame(() => { due = 0; paint() }) };
const repeek = () => { peekDue ||= requestAnimationFrame(() => { peekDue = 0; syncPeek() }) };
document.addEventListener("selectionchange", () => { const s = sideOf(getSelection().anchorNode); if (s !== undefined && +s !== side) enter(s); repaint() });
addEventListener("resize", repaint);
addEventListener("scroll", () => { if (far) repaint(); else if (peekData) repeek() }, { passive: true });
visualViewport?.addEventListener("resize", () => { if (peekData) repeek() });
visualViewport?.addEventListener("scroll", () => { if (peekData) repeek() });
function caret(x, y) {
  const p = document.caretPositionFromPoint?.(x, y), r = !p && document.caretRangeFromPoint?.(x, y);
  return p ? { node: p.offsetNode, at: p.offset } : r ? { node: r.startContainer, at: r.startOffset } : null;
}
/** The character under the pointer, or -1 beside the text. */
function under(el, x, y) {
  const p = caret(x, y);
  if (!p || !el.contains(p.node)) return -1;
  const o = offset(el, p.node, p.at), off = k => Math.min(...[...k >= 0 && stretch(el, k, k + 1)?.getClientRects() || []].filter(r => y >= r.top - 6 && y <= r.bottom + 6).map(r => Math.max(r.left - x, x - r.right, 0)), Infinity);
  const [k, far] = [o - 1, o].map(k => [k, off(k), LETTER.test(el.textContent[k] ?? "") ? 0 : 1.5]).sort((a, b) => a[1] + a[2] - b[1] - b[2])[0];        // rather the letter than the space beside it
  return far <= 2 ? k : -1;
}
let down = { x: 0, y: 0 }, last = { t: 0, x: 0, y: 0, n: 0 };
main.addEventListener("pointerdown", e => { const s = sideOf(e.target); if (s !== undefined) enter(s); down = { x: e.clientX, y: e.clientY }; peek.classList.add("pass") });
const endMainDrag = () => { peek.classList.remove("pass") };
addEventListener("pointerup", endMainDrag);
addEventListener("pointercancel", () => { endMainDrag(); if (peekHold) { peekHold = false; repaint() } });
main.addEventListener("mousedown", e => { if (e.button || e.shiftKey) return; if (e.detail > 1) e.preventDefault(); else getSelection().removeAllRanges() });
main.addEventListener("click", e => {
  const el = e.target.closest("[data-side]");
  if (!el || e.button || e.shiftKey || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 4) return;                     // the end of a drag
  const again = e.timeStamp - last.t < 450 && Math.hypot(e.clientX - last.x, e.clientY - last.y) < 12;
  last = { t: e.timeStamp, x: e.clientX, y: e.clientY, n: again ? last.n + 1 : 1 };
  const at = under(el, e.clientX, e.clientY), span = at >= 0 && around(tied[rows.indexOf(el.parentElement)], side, at, last.n, el), r = span && stretch(el, ...span);
  if (r) getSelection().setBaseAndExtent(r.startContainer, r.startOffset, r.endContainer, r.endOffset); else getSelection().removeAllRanges();
});
document.addEventListener("copy", e => {
  const text = chosen().map(c => c.el.textContent.slice(c.a, c.z)).join("\n\n");
  if (text) { e.clipboardData.setData("text/plain", text); e.preventDefault() }
});
addEventListener("keydown", e => { if (e.key === "Escape") { getSelection().removeAllRanges(); dismissTip() } });

/* ---------- the bar at the top ---------- */
const kept = { get: (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d } catch { return d } }, set: (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)) } catch {} } };
const top = () => { let a = 0, z = shown.length - 1; while (a < z) { const m = (a + z) >> 1; shown[m].getBoundingClientRect().bottom > 66 ? z = m : a = m + 1 } return a };
const heads = [...document.querySelectorAll("#contents option")].map(o => +o.value);
const place = "page-for-page/" + title + "/" + rows.length;
function moved() {
  if (main.hidden) return;
  const at = top(); kept.set(place, at);
  if (heads.length) $("#contents").value = heads.findLast(h => h <= at) ?? heads[0];
}
let rest; addEventListener("scroll", () => { clearTimeout(rest); rest = setTimeout(moved, 150) }, { passive: true });
if (heads.length) $("#contents").onchange = e => { rows[e.target.value].scrollIntoView(); e.target.blur() };
let size = kept.get("page-for-page/size", 18);
function resize(by) {
  const at = rows[top()], was = at?.getBoundingClientRect().top;
  size = Math.min(34, Math.max(12, size + by)); root.style.setProperty("--fs", size + "px"); kept.set("page-for-page/size", size);
  if (by && at && scrollY > 4) scrollBy(0, at.getBoundingClientRect().top - was);
  repaint();
}
for (const b of document.querySelectorAll(".size")) b.onclick = () => resize(+b.dataset.by);

for (const img of document.querySelectorAll("img.same")) img.src = img.closest(".row").querySelector("img").src;            // a picture stands on both sides but is stored once
if (!kept.get("page-for-page/hint", 0) && tied.some(Boolean)) {
  tip = document.createElement("div"); tip.id = "tip"; tip.setAttribute("role", "note");
  const dot = document.createElement("span"); dot.className = "tip-dot"; dot.setAttribute("aria-hidden", "true");
  const msg = document.createElement("span"); msg.className = "tip-text"; msg.dir = "auto"; msg.textContent = ui[0];
  const close = document.createElement("button"); close.type = "button"; close.className = "tip-close"; close.setAttribute("aria-label", ui[1]);
  const x = document.createElement("span"); x.setAttribute("aria-hidden", "true"); x.textContent = "×"; close.append(x);
  close.onclick = dismissTip;
  tip.append(dot, msg, close);
  document.body.append(tip);
}
resize(0);
history.scrollRestoration = "manual";
if (kept.get(place, 0) > 0) shown[Math.min(shown.length - 1, kept.get(place, 0))]?.scrollIntoView();
moved();
