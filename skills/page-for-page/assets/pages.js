
/* ==========================================================================================================
   The pages as they were printed. Only in books made from a PDF, and added after reader.js.
   Left: the picture of the page. Right: the same picture with the translation set over the words it replaces.
   All measures are in points of the PDF; --z says how large a point is on the screen.
   ========================================================================================================== */
const { pages, crop, blocks } = JSON.parse($("#sheets").textContent);
const desk = $("#desk"), LANG = root.lang, tight = /^(?:ja|zh|ko)\b/.test(LANG);
const make = (tag, cls = "", css = "") => { const e = document.createElement(tag); e.className = cls; e.style.cssText = css; return e };
const px = v => `calc(var(--z)*${v.toFixed(2)}px)`;
const put = (e, [x, y, w, h]) => { e.style.left = px(x); e.style.top = px(y); if (w !== undefined) e.style.width = px(w); if (h !== undefined) e.style.height = px(h); return e };
const middle = list => list.toSorted((a, b) => a - b)[list.length >> 1];
blocks.forEach((b, i) => {
  b.i = i;
  b.el = [0, 1].map(s => cell(rows[b.row], s));                                         // its text, in the running text or beside it
  b.live = !b.el[1].classList.contains("todo") && b.el[1].textContent !== b.el[0].textContent;
  if (!b.live) b.el[1] = b.el[0];                                                       // left as it is, or not translated yet: the right page shows the original
  b.head = /^h/.test(b.k);
});
const on = pages.map(() => []);                                                         // page -> [block, number of the frame]: a paragraph may run over a column or a page
blocks.forEach(b => b.frames.forEach((f, k) => on[f.p].push([b, k])));
const pictures = [];
function picture(n) {
  if (!pictures[n]) { const data = atob(document.querySelectorAll("script.page")[n].textContent.trim()); pictures[n] = URL.createObjectURL(new Blob([Uint8Array.from(data, c => c.charCodeAt(0))], { type: "image/webp" })) }
  return pictures[n];
}
// figures and tables in the running text are pieces of the page picture
const frames = new IntersectionObserver(es => { for (const e of es) if (e.isIntersecting) { e.target.style.backgroundImage = `url(${picture(+e.target.dataset.p)})`; frames.unobserve(e.target) } }, { rootMargin: "100% 0px" });
for (const e of document.querySelectorAll(".crop")) frames.observe(e);

/* ---------- setting the translation ---------- */
const FONT = { ja: '"Hiragino Mincho ProN","YuMincho","Yu Mincho","Noto Serif JP",serif', zh: '"Songti SC","Noto Serif SC",SimSun,serif', ko: '"AppleMyungjo","Noto Serif KR",Batang,serif' }[LANG.split("-")[0]] ?? '"Iowan Old Style",Charter,"Palatino Linotype",Georgia,serif';
const LEADING = tight ? [1.38, 1.62] : [1.16, 1.36], TITLE = ";word-break:auto-phrase;text-wrap:balance;";
const BULLET = /^(?:[•●▪◦‣∙]|\(?(?:\d{1,2}|[a-z]|[ivx]{1,4})[.)])\s*/;
const body = b => b.k === "p" || b.k === "li";
const text = (b, a = 0, z = Infinity) => a < Math.min(z, b.el[1].textContent.length) ? stretch(b.el[1], a, Math.min(z, b.el[1].textContent.length)).cloneContents() : document.createTextNode("");
const meter = document.body.appendChild(make("div", "t"));
/** Width and height of a text once it is set. Measured at double size, which rounds more finely. */
function measure(what, w, fs, lh, weight, extra = "") {
  meter.style.cssText = `visibility:hidden;left:-9999px;top:0;width:${w * 2}px;font:${weight} ${fs * 2}px/${lh} ${FONT};${extra}`; meter.lang = LANG;
  meter.replaceChildren(what); return meter.scrollHeight / 2;
}
function largest(lo, hi, fits) { if (fits(hi)) return hi; for (let i = 0; i < 8; i++) { const m = (lo + hi) / 2; fits(m) ? lo = m : hi = m } return lo }
/** The room a frame of the original leaves for its translation. */
function room(b, k) {
  const f = b.frames[k], page = pages[f.p], own = f.lines.map(i => b.lines[i]), left = Math.min(...f.lines.map(i => b.lines[i][0]));
  const all = on[f.p].map(([o, j]) => ({ o, box: o.frames[j].box, rows: o.frames[j].rows })).filter(q => q.box !== f.box), loose = page.loose.map(box => ({ o: { k: "skip" }, box, rows: 1 })), near = [...all, ...loose];
  let [x, y, w, h] = f.box; const mid = b.center && (b.head || f.rows < 3);
  const level = near.filter(q => q.box[1] < y + h - 1 && q.box[1] + q.box[3] > y + 1);   // what stands beside it
  if (mid) {
    const c = x + w / 2, free = level.map(q => q.box[0] + q.box[2] / 2 > c ? q.box[0] - c - 5 : c - q.box[0] - q.box[2] - 5);
    const half = Math.max(w * .52, Math.min(c - crop[0] * page.w - 8, crop[1] * page.w - 8 - c, Math.max(w * .54, page.w * .3), ...free)); x = c - half; w = half * 2;
  }
  else if (f.rows < 2 || b.head) {                                                       // a lone line may run on to the edge of its column, or of the page when nothing stands beside it
    const texts = all.filter(q => q.o.k !== "skip"), from = Math.min(left, ...texts.map(q => q.box[0])), edge = Math.max(page.w - from, ...texts.map(q => q.box[0] + q.box[2]));
    const column = all.filter(q => q.rows > 1 && !q.o.center && q.o.live && Math.abs(q.box[0] - x) < 9).map(q => q.box[0] + q.box[2]), beside = level.filter(q => q.box[0] >= x + w).map(q => q.box[0] - 12);
    w = Math.max(x + w, ...column.length ? column : [Math.min(edge, ...beside)]) - x;
  }
  const last = own.at(-1), below = near.filter(q => q.box[1] > y + h - 2 && q.box[0] < x + w - 3 && q.box[0] + q.box[2] > x + 3).map(q => q.box[1]);
  const next = Math.min(...below, page.h * .96, last[1] + last[3] + last[6] + 1), gap = next - y - h;
  return { x, y, w, h, mid, room: Math.max(h, next - y - Math.max(2, Math.min(b.size * .5, gap * .55))) };            // some of the space between paragraphs stays
}
const settings = [];
/** Size, leading and line breaks of every paragraph that begins on a page. */
function typeset(p) {
  if (settings[p]) return settings[p];
  const out = settings[p] = new Map(), sizes = new Map(), live = on[p].filter(([b, k]) => !k && b.live).map(([b]) => b);
  for (const b of live) {
    const spots = b.frames.map((_, k) => room(b, k)), weight = b.head || b.bold ? 700 : 400, tightest = b.head ? 1.24 : LEADING[0], all = b.el[1].textContent;
    // the first line steps in, or the rest hangs behind a bullet, as in the original
    const start = b.frames[0].lines.map(i => b.lines[i]), rest = start.filter(l => l[1] > start[0][1] + start[0][3] * .6), step = rest.length && !b.center ? start[0][0] - Math.min(...rest.map(l => l[0])) : 0;
    const bullet = step < -.4 * b.size && spots.length < 2 && BULLET.exec(all)?.[0] || "", hang = bullet ? -step : 0, inset = !bullet && step > .5 * b.size && step < 5 * b.size ? step : 0;
    const w = Math.min(...spots.map(f => f.w)), held = (fs, lh) => spots.map(f => Math.max(1, Math.floor((f.room + (lh - 1) * fs * .7) / (fs * lh))));
    const o = { spots, weight, w, held, bullet, hang, inset, tightest };
    o.fits = (fs, lh) => measure(text(b, bullet.length), (w - hang) * .993, fs, lh, weight, (b.head ? TITLE : "") + (inset ? `text-indent:${(o.em || tight ? fs : inset) * 2}px` : "")) <= held(fs, lh).reduce((a, c) => a + c, 0) * fs * lh + .6;
    o.fs = largest(b.size * .5, b.size * (tight ? .97 : 1), v => o.fits(v, tightest));
    out.set(b, o); if (body(b)) sizes.set(b.size, [...sizes.get(b.size) ?? [], o.fs]);
  }
  // body text keeps one size on the page, as the original does; what room is left goes between the lines
  for (const [b, o] of out) {
    if (tight && o.inset) { o.inset = 0; o.em = 1 }
    if (body(b)) {
      const usual = Math.max(sizes.get(b.size).toSorted((a, c) => a - c)[Math.floor((sizes.get(b.size).length - 1) / 2)], b.size * .7);
      if (o.fs < usual * .97) { o.tightest = tight ? 1.26 : 1.1; o.fs = largest(o.fs, usual, v => o.fits(v, o.tightest)) }        // rather a little closer than a little smaller
      o.fs = Math.min(o.fs, usual);
    }
    o.lh = largest(o.tightest, b.head ? 1.36 : LEADING[1], v => o.fits(o.fs, v));
  }
  const usual = [...out].filter(([b]) => body(b)).map(([, o]) => o.lh).sort((a, c) => a - c), common = usual[Math.floor((usual.length - 1) * .35)];
  for (const [b, o] of out) {
    if (body(b)) o.lh = Math.min(o.lh, common);
    const n = o.held(o.fs, o.lh); let sum = 0; o.cuts = [0];                            // where the text passes from one frame to the next
    for (let k = 1; k < n.length; k++) o.cuts.push(lineEnd(b, o, sum += n[k - 1]));
    o.cuts.push(b.el[1].textContent.length);
  }
  return out;
}
/** How many characters the first n lines hold. */
function lineEnd(b, o, n) {
  measure(text(b), o.w * .998, o.fs, o.lh, o.weight, `text-indent:${(o.em ? o.fs : o.inset) * 2}px`);
  const end = meter.getBoundingClientRect().top + n * o.fs * o.lh * 2 - 2; let lo = 0, hi = b.el[1].textContent.length;
  while (lo < hi) { const m = (lo + hi) >> 1; stretch(meter, m, m + 1).getBoundingClientRect().top < end ? lo = m + 1 : hi = m }
  return lo;
}
/** One frame of a paragraph on its page: patches over the printed words, and the translation on top. */
function lay(b, k) {
  const o = typeset(b.frames[0].p).get(b), f = b.frames[k], s = o.spots[k], page = pages[f.p], own = f.lines.map(i => b.lines[i]), patches = [];
  const others = [...on[f.p].flatMap(([q]) => q === b ? [] : q.lines.map((l, i) => [l, i, q]).filter(([, i, q]) => q.frames.some(g => g.p === f.p && g.lines.includes(i))).map(([l]) => l)), ...page.loose];
  const [bx, by, bw, bh] = f.box, clear = !others.some(l => l[0] < bx + bw && l[0] + l[2] > bx && l[1] < by + bh - 1 && l[1] + l[3] > by + 1);
  const even = clear && new Set(own.map(l => l[5])).size === 1;                          // one patch for the whole paragraph, or one for each of its lines
  for (const [x, y, w, h, ground] of even ? [[...f.box, own[0][5]]] : own.map(l => [...l.slice(0, 4), l[5]])) {
    const near = others.filter(l => l[0] < x + w && l[0] + l[2] > x), slim = b.cell ? .25 : 1.2;       // never over the row above or below, nor over the rules of a table
    const top = Math.max(y - slim, ...near.map(l => l[1] + l[3]).filter(v => v > y - 6 && v < y + h * .5)), low = Math.min(y + h + slim, ...near.map(l => l[1]).filter(v => v < y + h + 6 && v > y + h * .5));
    const patch = put(make("div", "patch"), [x - 1.5, top, w + 3, low - top]); patch.style.background = ground; patches.push(patch);
  }
  // links are blue, but a paragraph with links in it is not
  const grey = l => { const c = [1, 3, 5].map(i => parseInt(l[4].slice(i, i + 2), 16)); return Math.max(...c) - Math.min(...c) < 40 }, whole = b.lines.length > 1 && !b.head;
  const t = make("p", "t"), line = o.fs * o.lh, single = o.spots.length < 2 && f.rows < 2 && measure(text(b), s.w, o.fs, o.lh, o.weight) < line * 1.3;      // one line stays on the middle of the line it replaces
  t.lang = LANG; t.dir = "auto"; t.append(text(b, o.cuts[k], o.cuts[k + 1]));
  put(t, [s.x, single ? s.y + (s.h - line) / 2 : s.y - (o.lh - 1.16) * o.fs / 2, o.spots.length > 1 ? o.w : s.w]);
  t.style.font = `${o.weight} ${px(o.fs)}/${o.lh} ${FONT}`; t.style.color = (whole ? b.lines.find(grey) ?? b.lines[0] : b.lines[0])[4]; t.style.textAlign = s.mid ? "center" : f.rows > 1 && !b.head && (tight || o.w > o.fs * 34) ? "justify" : "";
  if (b.head) t.style.cssText += TITLE;
  if (!k && (o.em || o.inset)) t.style.textIndent = o.em ? "1em" : px(o.inset);
  if (o.hang) { const m = make("span", "", `display:inline-block;white-space:pre;width:${px(o.hang)};margin-left:${px(-o.hang)};text-indent:0`); m.textContent = o.bullet; t.style.paddingLeft = px(o.hang); t.replaceChildren(m, text(b, o.bullet.length)) }
  return { patches, t, from: o.cuts[k] };
}
/** Which stretch of the picture holds which characters of the original. */
function printed(b, k) {
  const f = b.frames[k], out = new Map();
  for (const [l, x0, x1, a, z] of b.map) if (f.lines.includes(l)) { if (!out.has(l)) out.set(l, []); out.get(l).push([x0, x1, a, z]) }
  return [...out].map(([l, words]) => ({ words, x: words[0][0], w: words.at(-1)[1] - words[0][0], y: b.lines[l][1], h: b.lines[l][3] }));
}

/* ---------- the sheets ---------- */
const part = crop[1] - crop[0], usualWidth = middle(pages.map(p => p.w * part)), sheets = [], NOTE = document.querySelector(".todo:not(:empty)")?.textContent ?? "";
const watch = new IntersectionObserver(es => { for (const e of es) { const s = sheets[e.target.dataset.n]; s.near = e.isIntersecting; if (s.near) open(s) } }, { rootMargin: "130% 0px" });
const panes = [0, 1].map(side => { const p = make("div", "pane"), s = make("div", "stack"); p.dataset.side = side; p.append(s); desk.append(p); return p });
panes.forEach((p, i) => p.addEventListener("scroll", () => { const q = panes[1 - i]; if (Math.abs(p.scrollLeft - q.scrollLeft) > 1) q.scrollLeft = p.scrollLeft }, { passive: true }));
pages.forEach((p, n) => {
  const cw = part * p.w, k = Math.min(1, usualWidth / cw);                               // a fold-out is shown as wide as the other pages
  const el = panes.map(pane => { const e = make("section", "sheet"); e.dataset.n = n; if (k < 1) e.style.setProperty("--z", `calc(var(--z0)*${k})`); e.style.width = px(cw); e.style.height = px(p.h); pane.firstChild.append(e); return e });
  sheets.push({ n, p, el, k, x0: crop[0] * p.w, bits: [] });
});
function open(s) {
  if (s.open) return; s.open = true; s.marks = []; s.bits = [];
  s.el.forEach((e, side) => { const inner = make("div", "in"), i = new Image(), m = make("div", "marks"); i.src = picture(s.n); i.alt = ""; inner.style.width = px(s.p.w); inner.style.left = px(-s.x0); inner.append(i, m); e.replaceChildren(inner); s.marks[side] = m });
  const inner = s.el[1].firstChild, texts = [];
  for (const [b, k] of on[s.n]) {
    const lines = printed(b, k); s.bits.push({ b, side: 0, lines });
    if (!b.live) { s.bits.push({ b, side: 1, lines }); continue }
    const { patches, t, from } = lay(b, k); s.marks[1].before(...patches); texts.push(t); s.bits.push({ b, side: 1, el: t, from, to: from + t.textContent.length });
  }
  inner.append(...texts);
  if (NOTE && on[s.n].some(([b]) => b.el[1] === b.el[0] && cell(rows[b.row], 1).classList.contains("todo")) && !texts.length) { const n = make("div", "note"); n.textContent = NOTE; inner.parentElement.append(n) }
  for (const o of sheets) if (o.open && !o.near && Math.abs(o.n - s.n) > 6) { o.open = false; o.bits = []; for (const e of o.el) e.replaceChildren() }
  draw();
}

/* ---------- choosing words on a sheet: the left one is a picture, so the browser's own selection does not reach it ---------- */
let sel = null, drag = null;                                                             // sel: { side, a: { b, o }, z: { b, o } }, o counts characters of the paragraph
const order = (p, q) => p.b.i - q.b.i || p.o - q.o;
function taken() {
  if (!sel) return [];
  const [a, z] = order(sel.a, sel.z) <= 0 ? [sel.a, sel.z] : [sel.z, sel.a], out = [];
  for (const b of blocks.slice(a.b.i, z.b.i + 1)) { const from = b === a.b ? a.o : 0, to = b === z.b ? z.o : b.el[sel.side].textContent.length; if (from < to) out.push([b, from, to]) }
  return out;
}
function draw() {
  const spans = [new Map(), new Map()], told = [];
  const add = (b, side, list, kind) => { if (list.length) spans[side].set(b, [...spans[side].get(b) ?? [], ...list.map(([a, z]) => [a, z, kind])]) };
  for (const [b, a, z] of taken()) {
    add(b, sel.side, [[a, z]], "own"); const t = tied[b.row];
    if (!b.live || !t) { add(b, 1 - sel.side, [[a, z]], "other"); continue }
    const m = mirror(t, sel.side, a, z, b.el[sel.side]); add(b, 1 - sel.side, m.strong, "other"); add(b, 1 - sel.side, m.faint, "faint");
    told.push(...m.strong.map(s => b.el[1 - sel.side].textContent.slice(...s)));
  }
  say(told);
  for (const s of sheets) if (s.open) {
    s.marks.forEach(m => m.replaceChildren());
    const home = s.el[1].getBoundingClientRect(), scale = z * s.k;
    for (const bit of s.bits) for (const [a, e, kind] of spans[bit.side].get(bit.b) ?? []) {
      const lamp = box => s.marks[bit.side].append(put(make("i", kind), box));
      if (bit.el) {
        const x = Math.max(a, bit.from) - bit.from, y = Math.min(e, bit.to) - bit.from;
        if (x < y) for (const r of stretch(bit.el, x, y).getClientRects()) lamp([(r.left - home.left) / scale + s.x0, (r.top - home.top) / scale, r.width / scale, r.height / scale]);
      } else for (const l of bit.lines) {
        const hit = l.words.filter(w => w[2] < e && w[3] > a); if (!hit.length) continue;
        const at = ([x0, x1, p, q], o) => x0 + (x1 - x0) * Math.min(1, Math.max(0, (o - p) / (q - p))), x = at(hit[0], a);
        lamp([x - .6, l.y - .8, at(hit.at(-1), e) - x + 1.2, l.h + 1.6]);
      }
    }
  }
}
/** Where the words of a text really stand: its box may reach over the column beside it. */
function extent(el) { const r = document.createRange(); r.selectNodeContents(el); return r.getBoundingClientRect() }
/** The place nearest to a point: o between two characters, c the character itself. */
function spot(side, x, y, limit = Infinity) {
  let best = null, far = limit;
  for (const s of sheets) {
    if (!s.open) continue; const r = s.el[side].getBoundingClientRect(); if (r.bottom < -400 || r.top > innerHeight + 400) continue;
    const zz = z * s.k, X = (x - r.left) / zz + s.x0, Y = (y - r.top) / zz;
    for (const bit of s.bits) if (bit.side === side) {
      if (bit.el) { const q = extent(bit.el), d = Math.max(q.left - x, x - q.right, 0) + 3 * Math.max(q.top - y, y - q.bottom, 0); if (d < far) { far = d; best = { bit, q } } }
      else for (const l of bit.lines) { const d = (Math.max(l.x - X, X - l.x - l.w, 0) + 3 * Math.max(l.y - Y, Y - l.y - l.h, 0)) * zz; if (d < far) { far = d; best = { bit, l, X } } }
    }
  }
  if (!best) return null;
  const { bit, q, l, X } = best, b = bit.b; let o, c;
  if (l) { const [x0, x1, a, e] = l.words.findLast(w => w[0] <= X) ?? l.words[0], part = Math.min(1, Math.max(0, (X - x0) / Math.max(.1, x1 - x0))) * (e - a); o = a + Math.round(part); c = a + Math.min(e - a - 1, Math.floor(part)) }
  else {
    const cx = Math.min(q.right - 1, Math.max(q.left + 1, x)), cy = Math.min(q.bottom - 1, Math.max(q.top + 1, y)), n = bit.to - bit.from;
    bit.el.style.zIndex = 1; const p = caret(cx, cy); bit.el.style.zIndex = "";           // boxes may overlap where words do not
    o = p && bit.el.contains(p.node) ? offset(bit.el, p.node, p.at) : y < (q.top + q.bottom) / 2 ? 0 : n;
    c = o && [...stretch(bit.el, o - 1, o)?.getClientRects() ?? []].some(r => cx >= r.left && cx < r.right && cy >= r.top - 3 && cy < r.bottom + 3) ? o - 1 : o; o += bit.from; c += bit.from;
  }
  return { b, o, c };
}
desk.addEventListener("pointerdown", e => {
  const s = e.target.closest("[data-side]")?.dataset.side; if (e.button || s === undefined) return;
  if (e.pointerType === "mouse") e.preventDefault();
  const at = spot(+s, e.clientX, e.clientY, 26), again = drag && e.timeStamp - drag.t < 450 && Math.hypot(e.clientX - drag.x, e.clientY - drag.y) < 12;
  if (e.shiftKey && sel?.side === +s && at) { sel.z = at; drag = { side: +s, from: sel.a, moved: true, held: true }; return draw() }
  drag = { side: +s, from: at ?? spot(+s, e.clientX, e.clientY), hit: !!at, x: e.clientX, y: e.clientY, t: e.timeStamp, n: again ? drag.n + 1 : 1, held: true, touch: e.pointerType !== "mouse" };
  if (!drag.touch) { sel = null; draw() }
});
addEventListener("pointermove", e => {
  if (!drag?.held || drag.touch || !drag.from || !drag.moved && Math.hypot(e.clientX - drag.x, e.clientY - drag.y) < 4) return;         // a finger scrolls, a mouse chooses
  drag.moved = true; drag.at = [e.clientX, e.clientY]; follow(); push();
});
function follow() { const at = spot(drag.side, ...drag.at); if (at) { sel = { side: drag.side, a: drag.from, z: at }; draw() } }
let tick = 0;
function push(again) {                                                                   // the page moves along when the pointer reaches its edge
  cancelAnimationFrame(tick); if (!drag?.held || !drag.at) return;
  const y = drag.at[1], over = y < 56 ? y - 56 : y > innerHeight - 8 ? y - innerHeight + 8 : 0; if (!over) return;
  if (again) { scrollBy(0, Math.sign(over) * Math.min(26, 5 + Math.abs(over) * .2)); follow() }
  tick = requestAnimationFrame(push);
}
addEventListener("pointerup", e => {
  if (!drag?.held) return; drag.held = false;
  if (drag.moved || Math.hypot(e.clientX - drag.x, e.clientY - drag.y) > 8) return;
  const { from, side: s } = drag, r = drag.hit && around(from.b.live ? tied[from.b.row] : null, s, from.c, drag.n, from.b.el[s]);
  sel = r ? { side: s, a: { b: from.b, o: r[0] }, z: { b: from.b, o: r[1] } } : null; draw();
});
addEventListener("pointercancel", () => { if (drag) drag.held = false });
document.addEventListener("copy", e => { const t = taken().map(([b, a, z]) => b.el[sel.side].textContent.slice(a, z)).join("\n\n"); if (t) { e.clipboardData.setData("text/plain", t); e.preventDefault() } });

/* ---------- size, place, and the way between page and running text ---------- */
const STEPS = [1, 1.25, 1.5, 1.8, 2.2, 2.8, 3.6];
let z = 1, zoom = kept.get(place + "/zoom", 1), mode = kept.get(place + "/mode", innerWidth > 900 ? "pages" : "text");
function fit() {
  const at = here(); z = Math.min(((desk.clientWidth - 2) / 2 - 12) / usualWidth, 3) * zoom;
  desk.style.setProperty("--z", z); desk.style.setProperty("--z0", z); if (at) go(...at); draw();
}
/** Where the reader is: the page and how far down it. */
function here() { const s = sheets.find(s => s.el[0].getBoundingClientRect().bottom > 64); if (!s) return null; const r = s.el[0].getBoundingClientRect(); return [s.n, scrollY < 4 ? -1 : (60 - r.top) / r.height] }
const go = (n, part = 0) => { const r = sheets[n].el[0].getBoundingClientRect(); part < 0 ? scrollTo(0, 0) : scrollBy(0, r.top - 60 + r.height * part) };
const pageOf = row => +(rows.slice(0, row + 1).findLast(r => r.classList.contains("pn"))?.dataset.p ?? 0);
function turn(to) {
  const page = mode === "pages" ? here()?.[0] ?? 0 : pageOf(top()); mode = to; sel = null; getSelection().removeAllRanges();
  desk.hidden = to !== "pages"; main.hidden = to === "pages"; kept.set(place + "/mode", to);
  for (const b of document.querySelectorAll("[data-mode]")) b.setAttribute("aria-pressed", b.dataset.mode === to);
  if (to === "pages") { fit(); go(page, page ? 0 : -1); draw() } else { const r = rows.find(r => +r.dataset.p === page); page ? r?.scrollIntoView() : scrollTo(0, 0); paint() }
  turned();
}
const standing = heads.map(h => { const f = blocks.find(b => b.row === h).frames[0]; return [h, f.p + f.box[1] / pages[f.p].h] });          // how far down the book each heading is
function turned() {
  const at = mode === "pages" ? here() : null, n = at ? at[0] : pageOf(top());
  if (document.activeElement !== $("#at")) $("#at").value = n + 1;
  if (!at) return;
  kept.set(place + "/page", at);
  if (heads.length) $("#contents").value = (standing.findLast(([, y]) => y < at[0] + Math.max(0, at[1]) + .06) ?? standing[0])[0];
}
let settle; addEventListener("scroll", () => { clearTimeout(settle); settle = setTimeout(turned, 140) }, { passive: true });
for (const b of document.querySelectorAll("[data-mode]")) b.onclick = () => turn(b.dataset.mode);
$("#jump").onsubmit = e => { e.preventDefault(); const n = Math.round(+$("#at").value.normalize("NFKC")) - 1; $("#at").blur(); if (pages[n]) mode === "pages" ? go(n) : rows.find(r => +r.dataset.p === n)?.scrollIntoView(); turned() };
$("#at").onfocus = e => e.target.select(); $("#at").onblur = turned;
if (heads.length) { const plain = $("#contents").onchange; $("#contents").onchange = e => { if (mode !== "pages") return plain(e); const b = blocks.find(b => b.row === +e.target.value), f = b.frames[0]; go(f.p, Math.max(0, f.box[1] - 14) / pages[f.p].h); e.target.blur() } }
for (const b of document.querySelectorAll(".size")) { const plain = b.onclick; b.onclick = () => { if (mode !== "pages") return plain(); const i = STEPS.findIndex(s => s >= zoom - .01); zoom = STEPS[Math.max(0, Math.min(STEPS.length - 1, i + +b.dataset.by))]; kept.set(place + "/zoom", zoom); fit() } }
addEventListener("keydown", e => {
  if (mode !== "pages" || e.target.closest?.("select,input")) return;
  if (e.key === "Escape") { sel = null; draw() }
  if (/^Arrow(Left|Right)$/.test(e.key)) { const [n, part] = here(), to = e.key === "ArrowRight" ? n + 1 : part > .05 ? n : n - 1; if (sheets[to]) { go(to); e.preventDefault() } }
});
let wide = innerWidth; addEventListener("resize", () => { if (innerWidth !== wide) { wide = innerWidth; if (mode === "pages") fit() } });
const from = kept.get(place + "/page", null);
turn(mode);
if (mode === "pages" && from) go(...from);
sheets.forEach(s => watch.observe(s.el[0]));
document.fonts.ready.then(() => { settings.length = 0; for (const s of sheets) if (s.open) { s.open = false; open(s) } });
