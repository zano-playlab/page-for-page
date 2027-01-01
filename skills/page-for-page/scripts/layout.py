"""Turns the lines of a printed page into paragraphs, headings, lists and captions, in the order they are read.

A PDF knows where its letters stand but not what belongs together. Everything here is measured against the page itself:
the usual size of its text, the usual distance between its lines, the usual width of its columns.
"""
import re

import language

CJK = "[" + language.CJK + "ー、。，．！？「」『』（）]"
UPPER = "A-ZÀ-ÖØ-Þ"
CAPTION = re.compile(r"(?:(?:Figure|Fig\.|FIG\.|Table|TABLE|Algorithm|Abb\.|Abbildung|Tabelle|Tableau|Figura|Tabla)\s*[\dIVX]+[a-z]?\s*(?:[:.|—–]|$|[" + UPPER + r"])|[図表]\s*\d)")
NUMBERED = re.compile(r"(?:\d{1,2}(?:\.\d{1,2})*\.?|[A-Z](?:\.\d+)+\.?|[B-HJ-Z]\.?|[AI]\.|[IVX]+\.)\s+[" + UPPER + "]")
LABEL = re.compile(r"\s*(?:[•●▪◦‣∙·*–—-]|\(?(?:\d{1,2}(?:\.\d{1,2})*|[A-Z](?:\.\d+)*|[IVXivx]{1,4}|[a-z])[.)]?)\s*$")      # the number of a heading or the bullet of a list, by itself
BULLET = re.compile(r"\s*(?:[•●▪◦‣∙·*–—-]\s+|\(?(?:\d{1,2}|[a-z]|[ivx]{1,4})[.)]\s+)\S")
DOT = re.compile(r"\s*[•●▪◦‣∙]")
END = re.compile(r"[.!?。！？:：”\"')\]」』]\s*$")
REAL = re.compile(r"[^\W\d_]{3,}|[" + language.CJK + "\uac00-\ud7af\u0e00-\u0e7f]")
PLAIN = re.compile(r"[(“\"]?[^\W\d_][\w’'-]{2,}[,.;:)”\"]*$")
MATHS = re.compile(r"[=∑∏∫≤≥≈∈∥→←±×√∂∆∇≜∝]")
SENTENCE = re.compile(r"(?:[^\W\d_][^\W\d_’'-]*[\w’'-]{2,}[,.;:]? (?:[^\W\d_]{1,2} )?){3}")
KEEPS_HYPHEN = re.compile(r"(?:^|[\s(])(?:self|well|high|low|cross|state|end|word|sentence|document|large|small)[-‐]$", re.I)


class Line:
    """One line of print. words: [start, end, x0, x1, bold, italic]"""
    __slots__ = "t x y w h s words n fg bg room _bold _maths".split()

    def __init__(self, t, x, y, w, h, s, words):
        self.t, self.x, self.y, self.w, self.h, self.s, self.words = t, x, y, w, h, s, words
        self.n, self.fg, self.bg, self.room, self._bold, self._maths = 0, "#111111", "#ffffff", 0, None, None

    right = property(lambda l: l.x + l.w)
    bottom = property(lambda l: l.y + l.h)
    mid = property(lambda l: l.y + l.h / 2)

    @property
    def bold(l):
        if l._bold is None:
            count = lambda ws: sum(letters(l.t[w[0]:w[1]]) for w in ws)
            l._bold = count(l.words) > 2 and count(w for w in l.words if w[4]) > 0.7 * count(l.words)
        return l._bold

    @property
    def maths(l):
        """Mathematics set on its own line: symbols, hardly a plain word."""
        if l._maths is None:
            ws = l.t.split()
            l._maths = bool(MATHS.search(l.t)) and not SENTENCE.search(l.t) and sum(1 for w in ws if PLAIN.match(w)) < len(ws) * 0.34
        return l._maths


def letters(t):
    return sum(1 for c in t if c.isalpha())


def half(v):
    return int(v * 2 + 0.5) / 2


def most(pairs):
    """The value that weighs most: [(value, weight)]"""
    seen = {}
    for k, n in pairs:
        seen[k] = seen.get(k, 0) + n
    return max(seen, key=seen.get) if seen else None


def same_row(p, q, share=0.55):
    return min(p.bottom, q.bottom) - max(p.y, q.y) > share * min(p.h, q.h)


class Block:
    """Lines that belong together. rows: the same lines, those standing side by side in one list"""

    def __init__(self, line):
        self.k, self.lines, self.rows, self.cell, self.pitch = "p", [line], [[line]], False, None


def paragraphs(lines, width, height, state):
    """-> the blocks of a page in reading order: dicts with k, src, em, map, size, box, rows, lines, ..."""
    number = lambda l: re.fullmatch(r"\W*\d{1,5}\W*", l.t) and (l.y > height * 0.91 or l.bottom < height * 0.08)       # page numbers
    lines = by_column([l for l in lines if not number(l)], width)
    if not lines:
        return []
    body = most((half(l.s), len(l.t)) for l in lines) or 10
    widths = [round(l.w / 6) * 6 for l in lines if l.w > width * 0.2]
    often = most((w, 1) for w in widths)
    full = often if sum(1 for w in widths if abs(w - often) < 9) > 4 else width * 0.7                                   # how wide a full line is

    # a page of contents: hardly a line is full or ends a sentence, so every line is an entry of its own
    def filled(l):
        kin = [o for o in wordy if abs(o.x - l.x) < 6]
        return sum(1 for o in kin if abs(o.right - l.right) < width * 0.03) > 3 and l.w > 0.8 * max(o.w for o in kin)
    wordy = [l for l in lines if re.search(r"\s", l.t.strip())]
    entries = len(wordy) > 5 and sum(1 for l in wordy if filled(l)) < len(wordy) * 0.25
    steps = [round((l.y - p.y) * 2) / 2 for p, l in zip(lines, lines[1:]) if half(l.s) == body and half(p.s) == body and abs(l.x - p.x) < 3 and l.y > p.y + 2]
    usual = most((s, 1) for s in steps) if len(steps) > 5 else 0                                                        # from line to line in body text

    blocks, cur = [], None
    for at, l in enumerate(lines):
        if cur is None:
            cur = Block(l)
            blocks.append(cur)
            continue
        p, first, em = cur.lines[-1], cur.lines[0], max(4, l.s)
        left, wide = min(r[0].x for r in cur.rows), max(q.right for q in cur.lines)
        after = lines[at + 1] if at + 1 < len(lines) else None
        row, head = same_row(p, l), " ".join(q.t for q in cur.rows[0])
        beside = after is not None and same_row(l, after) and after.x > l.right + 0.95 * em
        fresh = False
        if row and l.x - p.right > 3 * em and re.match(r"\(?[b-h]\)\s", l.t):                                           # (a) ... (b) ... under two pictures side by side
            fresh = True
        else:
            opening = p.bold and not l.bold and re.search(r"[.:。：]$", p.t) and l.x - p.right < 2.2 * em                 # "Results.  We find that": bold words that open a paragraph
            flush = row and l.x - p.right < 2.2 * em and (len(cur.rows) > 1 and not cur.cell and abs(l.right - wide) < 0.6 * em
                                                          or after and after.x < left + em and abs(after.right - l.right) < 0.6 * em and after.y - l.y < 1.8 * l.h)       # a loosely set line
            if row and l.x - p.right > 0.95 * em and not opening and not flush and not (len(cur.rows[-1]) == 1 and len(cur.rows) == 1 and LABEL.match(p.t)):          # the next cell of a table
                if len(cur.rows) == 1:
                    cur.cell = True
                above = next((c for c in blocks[-4:] if c is not cur and abs(c.lines[0].x - l.x) < 0.5 * em and 0 < l.y - c.lines[-1].y < l.h * 1.5 and l.y > c.lines[-1].y
                              and abs(c.lines[-1].s - l.s) < 0.6 and not END.search(c.lines[-1].t) and l.t[:1].islower()), None)
                if above:
                    cur = above
                    cur.lines.append(l)
                    cur.rows.append([l])
                else:
                    cur = Block(l)
                    blocks.append(cur)
                cur.cell = True
                continue
            if row and l.x >= p.right - 1:
                cur.lines.append(l)
                cur.rows[-1].append(l)
                continue
            pitch = cur.pitch or (usual * 1.06 if usual and half(l.s) == body else l.h * 1.75)
            down = [l.bottom - p.bottom, l.y - p.y]                                                                     # a tall symbol stretches its line one way only: the smaller distance is the true one
            step = min(down, key=abs) if l.y > p.y else min(down)
            overlap, cells = min(wide, l.right) - max(left, l.x), any(len(r) > 1 and len(cur.rows) > 1 or len(r) > 2 for r in cur.rows)
            if len(cur.rows) == 1 and NUMBERED.match(head) and l.x > left + 0.7 * em and len(l.t) < 60 and 0 < step < l.h * 1.6 and abs(l.s - p.s) < 0.6 and not END.search(p.t):
                cur.lines.append(l)                                                                                     # the second line of a numbered heading hangs under its words
                cur.rows.append([l])
                cur.pitch = step
                continue
            title = NUMBERED.match(head) and len(cur.rows) < 4 and len(" ".join(q.t for q in cur.lines)) < 120 and not re.search(r"[.,;:]$", p.t)
            capital = l.t[:1].isupper() or l.t[:1].isdigit() or l.t[:1] in "“\"("
            fresh = (
                step < 0.2 * l.h                                                                                        # back to the top: another column
                or step > pitch * 1.32 + 0.6 or overlap <= 0
                or abs(l.s - p.s) > 0.12 * max(l.s, p.s) and min(len(l.t), len(p.t)) > 3
                or l.bold != p.bold and (len(cur.rows) == 1 and p.right - left < full * 0.9 or abs(l.s - p.s) > 0.6)
                or len(cur.rows) > 1 and l.x - left > 0.75 * em and l.x - cur.rows[-1][0].x > 0.75 * em and not cells     # indented first line
                or wide - p.right > 0.16 * (wide - left) and END.search(p.t) and len(cur.rows) > 1 and not cells          # the last line ended early
                or BULLET.match(l.t) and l.x <= left + 0.5 * em
                # a list without bullets: contents, addresses, verse
                or half(l.s) <= body * 1.12 and (entries or p.w < 0.62 * full or len(cur.rows) == 1 and l.x - left > 1.2 * em and p.right - left < 0.8 * full) and not CAPTION.match(first.t)
                and capital and not re.search(r"[-‐,;&]$|\s(?:of|the|and|an?|to|in|for|with|or|by|on|at|from|as|is|are)$", p.t, re.I) and (entries or not END.search(p.t))
                and not (DOT.match(first.t) and l.x > left + 0.8 * em)
                or CAPTION.match(l.t) and END.search(p.t)
                or title and p.right - left < (0.8 if len(cur.rows) > 1 and not p.bold else 0.72) * max(full, l.w)        # a numbered heading ends here
                or title and p.bold and len(cur.rows) > 1
                or NUMBERED.match(l.t) and len(l.t) < 70 and l.w < full * 0.7 and not re.search(r"[.,;:]$", l.t) and END.search(p.t)       # and one begins here
                or cur.cell and (beside or abs(l.x - left) > 0.8 * em)
                or l.maths != any(q.maths for q in cur.rows[-1]) and not (l.t[:1].islower() and not END.search(p.t) and abs(l.x - left) < 0.5 * em and step < pitch * 1.6)
                and (abs(l.x - left) > 1.2 * em or step > pitch * 1.2 or END.search(p.t))                                 # not when the symbols stand inside a sentence
                or CAPTION.match(first.t) and p.w < full * 0.84 and len(cur.rows[-1]) == 1 and step > 0
                or half(l.s) < body * 0.88 and re.match(r"(?:\d{1,2}|[*†‡§])\s?\S", l.t) and not re.match(r"\d+[.,]\d", l.t))          # the next footnote
            if not fresh:
                cur.pitch = step if len(cur.rows) == 1 else min(cur.pitch or step, step + 0.5)
        if fresh:
            cur = Block(l)
            blocks.append(cur)
        else:
            cur.lines.append(l)
            cur.rows.append([l])

    out = [describe(b, lines, width, height, body, entries, state) for b in reading(blocks, width)]
    # a short question among numbered questions is not a heading
    count = lambda b: int((re.match(r"\(?(\d{1,2})[.)]\s", b["src"]) or [0, 0])[1])
    for i, b in enumerate(out):
        if b["k"] == "h" and not b["bold"] and b["size"] < body * 1.08 and count(b) and any(
                o["k"] == "li" and abs(count(o) - count(b)) == 1 and abs(o["box"][0] - b["box"][0]) < 1.5 * b["size"] for o in out[max(0, i - 1):i] + out[i + 1:i + 2]):
            b["k"] = "li"
    # a line of its own is centred when it sits in the middle of the page or of the column it heads
    texts = [b for b in out if b["k"] == "p" and b["rows"] > 2]
    edge = min([b["box"][0] for b in texts], default=1e9)
    for b in out:
        if b["rows"] < 2 and not b["center"] and b["k"] != "li" and not (entries and b["size"] < body * 1.2):
            x, _, w, _ = b["box"]
            mid = x + w / 2
            b["center"] = (abs(mid - width / 2) < 0.015 * width and x > edge + b["size"] and w < width * 0.86
                           or any(abs(o["box"][0] + o["box"][2] / 2 - mid) < 0.008 * width and x > o["box"][0] + 1.2 * b["size"] for o in texts))
    # the cells of a table are centred when their column is
    for b in out:
        if b.get("cell") and b["rows"] < 2:
            x, _, w, _ = b["box"]
            column = [o["box"] for o in out if o is not b and o.get("cell") and o["box"][0] < x + w and o["box"][0] + o["box"][2] > x and abs(o["box"][2] - w) > 2]
            same = lambda f: sum(1 for o in column if abs(f(o) - f(b["box"])) < 1.3)
            middle = same(lambda q: q[0] + q[2] / 2)
            b["center"] = middle > same(lambda q: q[0]) and middle >= same(lambda q: q[0] + q[2])
    drawings(out, width, body)
    return bridge(out)


def describe(b, lines, width, height, body, entries, state):
    first, size, text = b.lines[0], half(most((l.s, len(l.t)) for l in b.lines)), " ".join(l.t for l in b.lines)
    x, y, x1, y1 = min(l.x for l in b.lines), min(l.y for l in b.lines), max(l.right for l in b.lines), max(l.bottom for l in b.lines)
    cells, rows = sum(1 for r in b.rows if len(r) > 2), len(b.rows)
    joined = join(b.lines)
    strong = any(l.bold for l in b.lines) and all(l.bold or len(l.t) < 9 for l in b.lines)
    joined["em"] = [] if cells else [e for e in joined["em"] if not (e[2] == "b" and (strong or e[1] - e[0] > 0.9 * len(joined["src"])))]
    prose = [w for w in text.split() if w]
    above = max([0] + [l.bottom for l in lines if l not in b.lines and l.bottom <= y + 3 and l.right > x and l.x < x1]) if y > height * 0.8 else 0
    close = above and y - above < size * 1.1 and abs(size - body) < 0.08 * body                                          # the last line of a full page, not a running foot
    goes = text[:1].islower() and abs(size - body) < 0.08 * body and re.search(r"[.!?:;]$", text)                        # the end of a sentence from the page before, not a running head
    # a large line at the very top is a title, unless the pages around it carry one like it: then it is a running head
    title = "around" in state and rows < 2 and y1 < height / 2 and size > body * 1.25 and not any(abs(s - size) < 0.6 for s in state["around"])
    k = "p"
    if not close and not goes and not title and ((y < height * 0.06 or y1 > height * 0.94) and rows < 2 and len(text) < 90 or y > height * 0.925 and rows < 4):
        k = "skip"
    elif CAPTION.match(first.t):
        k = "cap"
    elif (cells or all(any(l.maths for l in r) for r in b.rows) or not prose or sum(1 for w in prose if REAL.search(w)) < 0.34 * len(prose) or len(text) < 3 and not REAL.search(text)
          or len(text) < 14 and rows < 2 and not re.search(r"(?:^|[\s(])[^\W\d_]{4,}(?:$|[\s.,:;)])", text) and not re.search(CJK, text)):
        k = "skip"
    elif rows <= 3 and (size > body * 1.12 and not text[:1].islower() and not (len(text) > 110 and re.search(r"[.;。；]$", text))
                        or strong and not b.cell and size > body * 0.93 and len(text) < 160 and not text[:1].islower() and not re.search(r"[,;]$", text)
                        or NUMBERED.match(text) and len(text) < 90 and not re.search(r"[.,;]$", text)
                        or re.match(r"(?:Abstract|References|Acknowledg|Introduction|Conclusion)", text, re.I) and len(text) < 40):
        k = "h"
    elif size < body * 0.88:
        k = "fn"
    elif re.match(r"\s*(?:[•●▪◦‣∙]|\(?\d{1,2}[.)])\s", first.t):
        k = "li"
    if k == "h":
        state["refs"] = bool(re.match(r"(?:\W*\d*\.?\s*)?(?:references|bibliography|works cited|literatur(?:verzeichnis)?|références|bibliographie|参考文献|引用文献)\s*$", text.strip(), re.I))
    elif state.get("refs") and k != "skip":
        k = "ref"
    center = False if k == "li" or entries and size < body * 1.2 else centred(b.rows, x, x1) if rows > 1 else abs(x + x1 - width) < 0.03 * width and x > width * 0.2
    return dict(joined, k=k, size=size, box=[x, y, x1 - x, y1 - y], bold=strong, center=bool(center), rows=rows, lines=b.lines, **({"cell": True} if b.cell else {}))


def by_column(lines, width):
    """Where a page is set in columns, its lines are put in the order they are read: a table can make the PDF hand them over row by row."""
    groups = []
    for l in sorted((l for l in lines if l.w > width * 0.2), key=lambda l: l.x):
        if groups and l.x - groups[-1][0] < 5:
            groups[-1][1].append(l)
        else:
            groups.append((l.x, [l]))
    columns = []
    for x, kin in groups:
        if len(kin) > 5:
            end = sorted(l.right for l in kin)[int(len(kin) * 0.8)]
            if not columns or x > columns[-1][1] - 4:
                columns.append((x, end))
    if len(columns) < 2:
        return lines
    gutters = [(p[1] + q[0]) / 2 for p, q in zip(columns, columns[1:])]
    across = lambda l: any(l.x < g - 9 and l.right > g + 9 for g in gutters)
    walls = sorted(l.mid for l in lines if across(l) and not any(o is not l and same_row(o, l, 0.5) for o in lines))

    def place(l):
        on = l.mid in walls and across(l)
        return (2 * sum(1 for w in walls if w < l.mid) + on, 0 if on else sum(1 for g in gutters if l.x + l.w / 2 > g))
    bands = {}
    for l in lines:
        bands.setdefault(place(l), []).append(l)
    out = []
    for key in sorted(bands):
        rows = []                                  # lines that stand side by side are read from left to right
        for l in sorted(bands[key], key=lambda l: l.mid):
            home = next((r for r in rows[-2:] if all(same_row(l, o, 0.5) and (o.right < l.x + 2 or l.right < o.x + 2) for o in r)), None)
            home.append(l) if home else rows.append([l])
        out += [l for r in rows for l in sorted(r, key=lambda l: l.x)]
    return out


def reading(blocks, width):
    """Columns are read one after the other; whatever runs across them comes in between."""
    class Place:
        def __init__(self, b):
            self.b, self.x0, self.x1 = b, min(l.x for l in b.lines), max(l.right for l in b.lines)
            self.y, self.y1 = min(l.y for l in b.lines), max(l.bottom for l in b.lines)
    places, columns = [Place(b) for b in blocks], []
    share = lambda p, q: min(p[1], q[1]) - max(p[0], q[0])
    for q in sorted((q for q in places if len(q.b.rows) > 2 and not q.b.cell and width * 0.12 < q.x1 - q.x0 < width * 0.55), key=lambda q: q.x0):
        c = next((c for c in columns if share(c, (q.x0, q.x1)) > 0.5 * min(c[1] - c[0], q.x1 - q.x0)), None)
        if c:
            c[0], c[1], c[2] = min(c[0], q.x0), max(c[1], q.x1), c[2] + len(q.b.rows)
        else:
            columns.append([q.x0, q.x1, len(q.b.rows)])
    columns = [c for c in columns if c[2] > 4]
    if len(columns) < 2 or any(c[0] < b[1] - 4 for b, c in zip(columns, columns[1:])):
        return blocks
    for q in places:
        on = [i for i, c in enumerate(columns) if share(c, (q.x0, q.x1)) > 0.15 * (c[1] - c[0])]
        q.across = len(on) > 1
        q.column = on[0] if on else min(range(len(columns)), key=lambda i: abs(columns[i][0] + columns[i][1] - q.x0 - q.x1))
    walls = [(q.y + q.y1) / 2 for q in places if q.across]
    band = lambda q: 2 * sum(1 for w in walls if w < (q.y + q.y1) / 2) + q.across
    return [q.b for q in sorted(places, key=lambda q: (band(q), q.column, q.y, q.x0))]


def drawings(out, width, body):
    """Words inside a drawing stay part of the drawing."""
    for c in out:
        if c["k"] != "cap" or not re.match("fig|図|abb", c["src"], re.I):
            continue
        cx, y, cw, _ = c["box"]
        mid = cx + cw / 2
        x, w = (0, width) if abs(mid - width / 2) < width * 0.08 else (0, width * 0.51) if mid < width / 2 else (width * 0.49, width * 0.51)
        over = [b for b in out if b is not c and b["box"][1] + b["box"][3] <= y + 2 and min(x + w, b["box"][0] + b["box"][2]) > max(x, b["box"][0])]
        text = lambda b: b["k"] in ("p", "li", "h", "ref") and (b["rows"] > 2 and b["size"] > body * 0.92 or b["k"] == "h" and b["size"] > body * 1.05)
        top = max([0] + [b["box"][1] + b["box"][3] for b in over if text(b)])
        if y - top > 26:
            for b in over:
                if not text(b) and b["k"] != "cap" and b["box"][1] > top - 2 and (len(b["src"]) < 90 and not re.match(r"\(?[a-z]\)\s", b["src"], re.I) or b["size"] < body * 0.8):
                    b["k"] = "skip"


def frame(b):
    return {"box": b["box"], "rows": b["rows"], "lines": b["lines"]}


def merge(a, b):
    """b goes on where a stopped."""
    a.update(join(a["lines"] + b["lines"]), lines=a["lines"] + b["lines"], rows=a["rows"] + b["rows"])


def bridge(blocks):
    """A paragraph that goes on at the top of the next column is one paragraph in two frames."""
    out = []
    for b in blocks:
        plain = b["k"] == "p" and not b.get("cell")
        # the same column, picked up again after something else on the page
        up = plain and next((o for o in reversed(out) if o["k"] in ("p", "li") and not o.get("cell") and "frames" not in o and abs(o["box"][0] - b["box"][0]) < 4
                             and abs(o["size"] - b["size"]) < 0.6 and -3 < b["box"][1] - o["box"][1] - o["box"][3] < 0.6 * b["size"]), None)
        if up and not END.search(up["src"]) and (up is not out[-1] or b["src"][:1].islower()):
            merge(up, b)
            x, y = min(up["box"][0], b["box"][0]), up["box"][1]
            up["box"] = [x, y, max(up["box"][0] + up["box"][2], b["box"][0] + b["box"][2]) - x, b["box"][1] + b["box"][3] - y]
            continue
        a = plain and next((o for o in reversed(out) if not o.get("cell") and (o["k"] == "h" or o["k"] in ("p", "li") and abs(o["size"] - b["size"]) < 0.6)), None)
        if a and a["k"] != "h" and "frames" not in a and b["box"][1] < a["box"][1] and b["box"][0] > a["box"][0] + a["box"][2] * 0.5 and goes_on(a["src"], b["src"]):
            a["frames"] = [frame(a), frame(b)]
            merge(a, b)
        else:
            out.append(b)
    return out


def goes_on(before, after):
    return not re.search(r"[.!?。！？:：][)”\"’»\]]*\s*$", before) and bool(after[:1].islower() or after[:1].isdigit() or after[:1] == "(" or re.match(CJK, after) or before.endswith("-"))


def centred(rows, x, x1):
    starts, widths = [r[0].x for r in rows], [r[-1].right - r[0].x for r in rows]
    return max(starts) - min(starts) > 4 and max(widths) - min(widths) > 8 and all(abs((r[0].x + r[-1].right) / 2 - (x + x1) / 2) < 4 for r in rows)


def top_edge(l, height):
    return l.y < height * 0.06


KNOWN = set()


def learn(lines):
    """Every word that stands whole somewhere in the document."""
    KNOWN.clear()
    before = ""
    for l in lines:
        words = re.findall(r"[\w’'‐-]+", l.t.lower())
        KNOWN.update(w for w in words[1 if before.endswith(("-", "‐")) else 0:] if not w.endswith(("-", "‐")))
        before = l.t


def broken(src, rest):
    """A line ends in "pre-", the next begins with "diction": one word, or two that belong together? The rest of the document knows."""
    head, tail = re.search(r"[\w’'‐-]*$", src).group()[:-1].lower(), re.match(r"[\w’'‐-]*", rest).group().lower()
    if head + tail in KNOWN:
        return True
    return head + "-" + tail not in KNOWN and not (re.split("[-‐]", head)[-1] in KNOWN and re.split("[-‐]", tail)[0] in KNOWN) and not KEEPS_HYPHEN.search(src)


def join(lines):
    """Lines as running text. map: where each word stands, [line, x0, x1, start, end]"""
    src, places, marks = "", [], []
    for n, l in enumerate(lines):
        if re.search(r"[^\W\d_][-‐\u00ad]$", src) and l.t[:1].islower():
            if broken(src, l.t):
                src = src[:-1]
                places[-1][4] -= 1
        elif src and not src[-1].isspace() and not (re.match(CJK, src[-1]) and re.match(CJK, l.t)):
            src += " "
        for i, (a, z, x0, x1, bold, italic) in enumerate(l.words):
            word = l.t[a:z]
            if i and l.t[l.words[i - 1][1]:a].strip() == "" and a > l.words[i - 1][1]:
                src += " "
            places.append([n, x0, x1, len(src), len(src) + len(word)])
            marks.append((len(src), len(src) + len(word), bold, italic))
            src += word
    em = []
    for flag, tag in ((2, "b"), (3, "i")):
        run = None
        for m in marks + [(0, 0, False, False)]:
            if m[flag] and run:
                run[1] = m[1]
            elif m[flag]:
                run = [m[0], m[1]]
            elif run:
                a, z = run
                z -= len(src[a:z]) - len(src[a:z].rstrip(",;."))
                if re.search(r"[^\W\d_]{3}", src[a:z]):                                                                 # single letters are variables
                    em.append([a, z, tag])
                run = None
    return {"src": src, "map": places, "em": em}
