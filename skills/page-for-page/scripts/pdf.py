"""Reads a PDF: a picture of every page, the lines of text with their exact places, and the paragraphs they make.

Needs pypdfium2 (reads and draws the pages) and Pillow (looks at the picture). Nothing is recognised here: a PDF without text
in it, a scan, is handed back to the AI as pictures.
"""
import collections
import ctypes
import io
import math
import os
import re

import language
import layout
from sources import Refuse, tidy

try:
    import pypdfium2 as pdfium
    import pypdfium2.raw as c
    from PIL import Image, ImageChops
except ImportError:
    raise Refuse("PDF files need two Python packages: pip install pypdfium2 pillow   (in a virtual environment if the system refuses), then run this again with that Python.")

WIDTH = 1500                                       # pixels across a page picture: sharp at half a wide screen
BOLD = re.compile(r"bold|black|heavy|semibd|demi|medi(?!um)|cmbx|sfbx|[-,]bd?$", re.I)
ITALIC = re.compile(r"ital|obli|slant|cmti|cmsl|sfti|[-,]it?$", re.I)
CLOSED = re.compile(r"[.!?。！？:：;；…][)\]”\"’»』」\s]*$")
ODD_TITLE = re.compile(r"untitled|microsoft|.*\.(?:docx?|tex|pdf|dvi|indd|qxd|pptx?|html?)$|[\d\s._-]*$|\(?anonymous", re.I)


# x0 x1: from left to right; top low: the ink itself; high deep: the height of its font; base: the line it stands on
Letter = collections.namedtuple("Letter", "ch x0 x1 top low high deep base size i")


class Letters:
    """The letters of a page as they stand on it: origin at the top left, in points."""

    def __init__(self, page):
        self.page, self.width, self.height = page, *page.get_size()
        self.text = page.get_textpage()
        # where a point of the PDF lands on the page, whatever way the page is turned or cut
        big, x, y = 1000, ctypes.c_int(), ctypes.c_int()

        def land(px, py):
            c.FPDF_PageToDevice(page.raw, 0, 0, int(self.width * big), int(self.height * big), 0, px, py, x, y)
            return x.value / big, y.value / big
        (e, f), (ax, ay), (bx, by) = land(0, 0), land(100, 0), land(0, 100)
        self.turn = ((ax - e) / 100, (ay - f) / 100, (bx - e) / 100, (by - f) / 100, e, f)

    def at(self, x, y):
        a, b, p, q, e, f = self.turn
        return a * x + p * y + e, b * x + q * y + f

    def font(self, i):
        flags = ctypes.c_int()
        size = c.FPDFText_GetFontInfo(self.text.raw, i, None, 0, flags)
        buffer = ctypes.create_string_buffer(max(1, size))
        c.FPDFText_GetFontInfo(self.text.raw, i, buffer, size, flags)
        name = buffer.value.decode("utf-8", "replace")
        return bool(BOLD.search(name) or flags.value & 1 << 18 or c.FPDFText_GetFontWeight(self.text.raw, i) >= 600 and not re.search("regu|roman", name, re.I)), bool(ITALIC.search(name) or flags.value & 1 << 6)

    def __iter__(self):
        """-> Letter, " " between two words, None at the end of a line"""
        raw, l, r, b, t, ox, oy, m, loose = self.text.raw, *(ctypes.c_double() for _ in range(6)), c.FS_MATRIX(), c.FS_RECTF()
        for i in range(c.FPDFText_CountChars(raw)):
            u = c.FPDFText_GetUnicode(raw, i)
            if u in (10, 13):
                yield None
                continue
            ch = "-" if u in (2, 0xFFFE) else chr(u) if u > 31 else ""
            if not ch or ch.isspace():
                yield " "
                continue
            c.FPDFText_GetMatrix(raw, i, m)
            a, b_, p, q, _, _ = self.turn
            along = (a * m.a + p * m.b, b_ * m.a + q * m.b)                       # the way the letter faces on the finished page
            if along[0] <= 0 or abs(along[1]) > 0.05 * along[0]:
                continue                                                         # set sideways or aslant: it stays part of the picture
            size = c.FPDFText_GetFontSize(raw, i) * math.hypot(m.c, m.d)
            c.FPDFText_GetCharBox(raw, i, l, r, b, t)
            c.FPDFText_GetLooseCharBox(raw, i, loose)
            c.FPDFText_GetCharOrigin(raw, i, ox, oy)
            (x0, y0), (x1, y1) = self.at(l.value, t.value), self.at(r.value, b.value)
            (u0, v0), (u1, v1) = self.at(loose.left, loose.top), self.at(loose.right, loose.bottom)
            base = self.at(ox.value, oy.value)[1]
            size = size or abs(v1 - v0) or 10
            top, low = base - min(size, max(0.7 * size, base - min(v0, v1))), base + min(0.35 * size, max(0.2 * size, max(v0, v1) - base))       # as high as the font, whatever the letter
            yield Letter(ch, min(x0, x1, u0), max(x0, x1, u1), min(y0, y1), max(y0, y1), top, low, base, size, i)


def lines_of(letters):
    """Letters -> words -> lines; a wide empty stretch means another cell or column."""
    out, line, word = [], [], []

    def end_word():
        if word:
            line.append(list(word))
            word.clear()

    def end_line():
        end_word()
        if line:
            out.extend(cut(list(line), letters))
            line.clear()
    for ch in letters:
        if ch is None:
            end_line()
        elif ch == " ":
            end_word()
        else:
            if word and (ch.x0 < word[-1].x0 - 2 * ch.size or abs(ch.low - word[-1].low) > 1.5 * ch.size):       # the PDF jumps without saying so
                end_line()
            word.append(ch)
    end_line()
    return out


RAISED = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def cut(words, letters):
    space = [q[0].x0 - p[-1].x1 for p, q in zip(words, words[1:])]
    tight = min([g for g in space if g > 0.3], default=0)
    out, start = [], 0
    for k in range(1, len(words) + 1):
        if k < len(words):
            size, gap = max(5, words[k - 1][0].size), space[k - 1]
            if not (gap > 1.5 * size or gap > size and gap > 3 * tight or gap < -3 * size):
                continue
        part, start = words[start:k], k
        all_ = [ch for w in part for ch in w]
        size = layout.most((round(ch.size, 1), 1) for ch in all_)
        base = layout.most((round(ch.base), 1) for ch in all_ if ch.size > size * 0.9)
        # the small raised number of a footnote is not a digit of the word before it
        part = [[ch._replace(ch=ch.ch.translate(RAISED)) if ch.size < size * 0.82 and ch.base < base - 0.1 * size else ch for ch in w] for w in part]
        t, ws = "", []
        for w in part:
            t += " " if t else ""
            bold, italic = letters.font(w[0].i)
            run = []                               # Japanese and Chinese have no spaces: every character keeps its own place
            for ch in w + [None]:
                if run and (ch is None or re.match(layout.CJK, ch.ch) or re.match(layout.CJK, run[-1].ch)):
                    text = "".join(r.ch for r in run)
                    ws.append((len(t), len(t) + len(text), min(r.x0 for r in run), max(r.x1 for r in run), bold, italic))
                    t += text
                    run = []
                if ch:
                    run.append(ch)
        # a line is as high as its letters; roots, sums and raised numbers may stick out, but not far
        level = [ch for ch in all_ if abs(ch.base - base) < 0.15 * size] or all_
        top, low = min(ch.high for ch in level), max(ch.deep for ch in level)
        top, low = max(top - 0.3 * size, min(top, min(ch.top for ch in all_))), min(low + 0.3 * size, max(low, max(ch.low for ch in all_)))
        x = min(ch.x0 for ch in all_)
        l = layout.Line(t, x, top, max(ch.x1 for ch in all_) - x, low - top, size, ws)
        if l.right > 0 and l.x < letters.width and l.bottom > 0 and l.y < letters.height:
            out.append(l)
    return out


def colours(lines, picture, scale):
    """The ground a line stands on, the colour of its letters, and how much empty room there is below it."""
    W, H = picture.size
    for l in lines:
        box = (max(0, int(l.x * scale) - 2), max(0, int(l.y * scale) - 2), min(W, int(l.right * scale) + 3), min(H, int(l.bottom * scale) + 3))
        if box[2] - box[0] < 2 or box[3] - box[1] < 2:
            continue
        found = sorted(picture.crop(box).getcolors((box[2] - box[0]) * (box[3] - box[1])), reverse=True)
        ground = found[0][1]
        far = lambda q: max(abs(q[0] - ground[0]), abs(q[1] - ground[1]), abs(q[2] - ground[2]))
        common = [(n, q) for n, q in found[:4000] if n > 2] or found
        reach = max(far(q) for _, q in common)
        ink = next((q for _, q in common if far(q) > reach * 0.7), None) if reach > 40 else None
        l.bg = "#%02x%02x%02x" % ground
        l.fg = "#%02x%02x%02x" % (ink or ((20, 20, 20) if sum(ground) > 380 else (240, 240, 240)))
        below = picture.crop((box[0], min(H - 1, box[3] + 2), box[2], min(H, box[3] + 2 + H // 4)))
        bar = ImageChops.difference(below, Image.new("RGB", below.size, ground)).convert("L").point(lambda v: 255 if v > 26 else 0).getbbox()
        l.room = (bar[1] if bar else below.size[1]) / scale


def store(picture, path):
    """Print is smallest with sixteen steps of each colour, photographs are not: whichever comes out smaller. -> the picture as it is stored"""
    ways = io.BytesIO(), io.BytesIO()
    picture.save(ways[0], "WEBP", quality=78, method=4)
    picture.point(lambda v: min(255, (v + 8) // 17 * 17)).save(ways[1], "WEBP", lossless=True, quality=50, method=3)
    data = min((w.getvalue() for w in ways), key=len)
    with open(path, "wb") as f:
        f.write(data)
    return Image.open(io.BytesIO(data)).convert("RGB")


def crops(blocks, width, height):
    """The page poured into one column. Every figure, table and formula stays one picture, next to its caption. -> blocks and [x, y, w, h] in reading order"""
    def meet(p, q, dx=0, dy=0):
        return p[0] < q[2] + dx and q[0] < p[2] + dx and p[1] < q[3] + dy and q[1] < p[3] + dy

    def both(p, q):
        return [min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3])]
    area = {id(b): [b["box"][0], b["box"][1], b["box"][0] + b["box"][2], b["box"][1] + b["box"][3]] for b in blocks}
    still = lambda b: b["k"] == "skip" or b.get("cell")
    edge = lambda b: b["rows"] < 2 and (area[id(b)][1] < height * 0.065 or area[id(b)][3] > height * 0.935)
    zones = []                                     # [area, blocks, caption]
    for b in blocks:
        if still(b) and not edge(b):
            zone = [area[id(b)], [b], None]
            while True:
                hit = [z for z in zones if meet(z[0], zone[0], 22, 13)]
                if not hit:
                    break
                for z in hit:
                    zone = [both(zone[0], z[0]), zone[1] + z[1], None]
                zones = [z for z in zones if not any(z is h for h in hit)]
            zones.append(zone)
    for b in blocks:
        if not still(b) and b["k"] != "cap" and b["rows"] < 4:
            q = area[id(b)]
            home = next((z for z in zones if len(z[1]) > 3 and q[0] > z[0][0] - 4 and q[2] < z[0][2] + 4 and q[1] > z[0][1] - 4 and q[3] < z[0][3] + 4), None)
            if home:
                home[1].append(b)
    inside = {id(b): z for z in zones for b in z[1]}
    part = lambda t: t["rows"] < 4 and re.match(r"\(?[a-z]\)\s", t["src"])                     # (a) ... (b) ... are inside the figure
    beside = {}                                    # a caption, or the first (a) above it -> comes the picture before it? and its area
    for b in blocks:                               # what lies between a caption and the nearest text is its picture
        if b["k"] != "cap":
            continue
        q = area[id(b)]
        near = [z[0] for z in zones if meet(z[0], q, 0, 34)]
        # a figure may be as wide as the column its caption stands in
        texts = [area[id(t)] for t in blocks if t["k"] in ("p", "li") and t["rows"] > 2 and not t.get("cell") and area[id(t)][0] < q[0] + 4 and area[id(t)][2] > q[2] - 4]
        if texts:
            near.append(min(texts, key=lambda t: t[2] - t[0]))
        x0, x1 = min([q[0]] + [n[0] for n in near]), max([q[2]] + [n[2] for n in near])
        column = [area[id(t)] for t in blocks if t is not b and id(t) not in inside and not edge(t) and not part(t) and min(x1, area[id(t)][2]) - max(x0, area[id(t)][0]) > 20]
        top, low = max([height * 0.05] + [t[3] for t in column if t[3] <= q[1] + 2]), min([height * 0.94] + [t[1] for t in column if t[1] >= q[3] - 2])
        if re.match("table|tab|表", b["src"], re.I):
            over = not (low - q[3] > 24 and any(meet(z[0], [x0, q[3], x1, q[3] + 30]) for z in zones))
        else:
            over = q[1] - top > 24
        room = [x0, top + 1, x1, q[1] - 1] if over else [x0, q[3] + 1, x1, low - 1]
        if room[3] - room[1] < (16 if any(meet(z[0], room) for z in zones) else 40):
            continue
        shape = room
        for z in zones:
            if z[2] is None and meet(z[0], room) and room[1] < (z[0][1] + z[0][3]) / 2 < room[3]:
                z[2] = b
                shape = both(shape, [z[0][0], max(room[1], z[0][1]), z[0][2], min(room[3], z[0][3])])
        first = next((t for t in blocks if over and part(t) and id(t) not in inside and meet(area[id(t)], shape)), b)
        beside[id(first)] = (over, shape)

    def piece(q, more):
        a, z = max(0, q[0] - 8), min(width, q[2] + 8)
        by = [area[id(t)] for t in blocks if id(t) not in inside and area[id(t)][0] < z and area[id(t)][2] > a]
        top, low = max([0, q[1] - more] + [t[3] for t in by if t[3] < q[1] + 3]), min([height, q[3] + more] + [t[1] for t in by if t[1] > q[3] - 3])
        return [a, top, z - a, low - top]
    out, shown = [], set()
    for b in blocks:
        z = inside.get(id(b))
        if z:
            if z[2] is None and id(z) not in shown:
                shown.add(id(z))
                out.append(piece(z[0], 4))
            continue
        if edge(b) and still(b):
            continue
        over, shape = beside.get(id(b), (None, None))
        if over:
            out.append(piece(shape, 0))
        out.append(b)
        if over is False:
            out.append(piece(shape, 0))
    return out


def over_the_page(pages):
    """A paragraph that runs over the page break is one paragraph. -> the second halves, which are now part of the first ones"""
    gone = set()
    for before, after in zip(pages, pages[1:]):
        text = lambda b: b["k"] in ("p", "li", "h", "ref") and not b.get("cell")
        a, z = next((b for b in reversed(before) if text(b)), None), next((b for b in after if text(b)), None)
        if not a or not z or id(a) in gone or a["k"] not in ("p", "li") or z["k"] != "p" or CLOSED.search(a["src"]) or language.MARK.match(z["src"]) or abs(a["size"] - z["size"]) > 0.15 * a["size"]:
            continue
        last = a["lines"][-1]
        box = a.get("frames", [a])[-1]["box"]
        if last.right < box[0] + box[2] - 2.5 * a["size"] and not z["src"][:1].islower():       # a line that stops short, and no small letter to go on with
            continue
        a["frames"] = a.get("frames") or [layout.frame(a)]
        a["frames"] += z.get("frames") or [layout.frame(z)]
        layout.merge(a, z)
        gone.add(id(z))
        for i, b in enumerate(after):              # a paragraph may go on over several pages
            if b is z:
                after[i] = a
    return gone


def level(text, size, title):
    """Papers and textbooks number their headings, which says more than the size of the letters."""
    if title:
        return "h1"
    if re.match(r"(?:\d{1,2}|[A-Z])(?:\.\d{1,2})+\.?\s", text):
        return "h3"
    if re.match(r"(?:\d{1,2}|[A-Z]|[IVX]+)\.?\s+\S|(?:abstract|references|acknowledg|introduction|conclusions?|appendix|bibliography)\b", text, re.I):
        return "h2"
    return "h1" if size > 1.45 else "h2" if size > 1.12 else "h3"


def title_of(info, first):
    title = tidy(info.get("Title", ""))
    if len(title) > 3 and not ODD_TITLE.match(title):
        return title
    top = [l for l in first["lines"] if l.y < first["h"] * 0.6 and re.search(r"[^\W\d_]{2}", l.t)]
    largest = max([l.s for l in top], default=0)
    guess = tidy(" ".join(l.t for l in [l for l in top if l.s > largest * 0.94][:4]))
    return guess if 3 < len(guess) < 200 else ""


def upright(pages):
    """A book set from top to bottom, as Japanese novels are: its columns are read like lines, from the right to the left. -> its paragraphs"""
    blocks, state = [], {}
    for p in pages:
        columns = [l for l in p["lines"] if l.h > 2 * l.w or len(l.t) < 3 and l.h > 0.8 * l.w and p["h"] * 0.08 < l.y < p["h"] * 0.9]          # page numbers and running heads stay level
        for l in columns:
            l.x, l.y, l.w, l.h = l.y, p["w"] - l.right, l.h, l.w
            l.words = [(a, z, l.x, l.right, bold, italic) for a, z, _, _, bold, italic in l.words]
        columns.sort(key=lambda l: (l.y, l.x))
        blocks.append(layout.paragraphs(columns, p["h"], p["w"], state))
    gone = over_the_page(blocks)
    usual = layout.most((b["size"], len(b["src"])) for bs in blocks for b in bs) or 10
    out = [b for bs in blocks for b in bs if id(b) not in gone]
    return [{"k": level(b["src"], b["size"] / usual, False) if b["k"] == "h" else "p" if b["k"] == "skip" else b["k"], "src": b["src"], "em": b["em"]} for n, b in enumerate(out) if b not in out[:n]]


def read(path, folder):
    try:
        doc = pdfium.PdfDocument(path)
        count = len(doc)
    except pdfium.PdfiumError as e:
        raise Refuse("This PDF is locked with a password. Ask for one that opens without it." if "assword" in str(e) else "This PDF is damaged and cannot be opened.")
    os.makedirs(os.path.join(folder, "pages"), exist_ok=True)
    pages, state = [], {}
    for n in range(count):
        page = doc[n]
        width, height = page.get_size()
        scale = WIDTH / width
        picture = page.render(scale=scale).to_pil().convert("RGB")
        name = "pages/%0*d.webp" % (max(3, len(str(count))), n + 1)
        picture = store(picture, os.path.join(folder, name))
        lines = lines_of(Letters(page))
        colours(lines, picture, scale)
        for l in lines:
            l.n = n
        pages.append({"w": round(width, 1), "h": round(height, 1), "img": name, "lines": lines})
    if sum(layout.letters(l.t) for p in pages for l in p["lines"]) < 25 * count:
        raise Refuse("There is no text in this PDF, only pictures of pages (a scan). The pictures are in %s. Look at them, write what they say into a .md file "
                     "(# for headings, an empty line between paragraphs) and open that file instead." % os.path.join(folder, "pages"))
    info = doc.get_metadata_dict()
    author = tidy(info.get("Author", ""))
    about = {"title": title_of(info, pages[0]), "author": author if len(author) < 80 else "", "files": {}}
    layout.learn(l for p in pages for l in p["lines"])
    if sum(len(l.t) for p in pages for l in p["lines"] if l.h > 2 * l.w) > 0.5 * sum(len(l.t) for p in pages for l in p["lines"]):
        return dict(about, blocks=upright(pages))
    strong = sum(layout.letters(l.t[w[0]:w[1]]) for p in pages for l in p["lines"] for w in l.words if w[4])
    if strong > 0.5 * sum(layout.letters(l.t) for p in pages for l in p["lines"]):                             # when everything is bold, nothing is
        for p in pages:
            for l in p["lines"]:
                l.words = [w[:4] + (False, w[5]) for w in l.words]
    listed, flow = [], []
    tops = [[l.s for l in p["lines"] if layout.top_edge(l, p["h"])] for p in pages]
    for n, p in enumerate(pages):
        state["around"] = [s for sizes in tops[max(0, n - 2):n] + tops[n + 1:n + 3] for s in sizes]              # two pages each way: left and right pages may differ
        listed.append(layout.paragraphs(p["lines"], p["w"], p["h"], state))
        flow.append(crops(listed[-1], p["w"], p["h"]))
        used = {id(l) for b in listed[-1] for l in b["lines"]}
        p["loose"] = [[round(v, 1) for v in (l.x, l.y, l.w, l.h)] for l in p["lines"] if id(l) not in used]     # page numbers and the like
    order = [[b for b in bs] for bs in listed]
    gone = over_the_page(listed)

    usual = layout.most((b["size"], len(b["src"])) for bs in order for b in bs if b["k"] == "p") or 10
    biggest = max([b["size"] for bs in order for b in bs if b["k"] == "h"], default=0)
    blocks, index = [], {}
    for bs in order:
        for b in bs:
            if id(b) in gone:
                continue
            index[id(b)] = len(blocks)
            if b["k"] == "h":
                b["k"] = level(b["src"], b["size"] / usual, b["size"] == biggest and b["lines"][0].n == 0)
            place = {id(l): i for i, l in enumerate(b["lines"])}
            frames = b.get("frames") or [layout.frame(b)]
            r1 = lambda values: [round(v, 1) for v in values]
            blocks.append({"k": b["k"], "src": b["src"], "em": b["em"], "size": b["size"], "bold": b["bold"], "center": b["center"], "cell": bool(b.get("cell")),
                           "frames": [{"p": f["lines"][0].n, "box": r1(f["box"]), "rows": f["rows"], "lines": [place[id(l)] for l in f["lines"]]} for f in frames],
                           "lines": [r1([l.x, l.y, l.w, l.h]) + [l.fg, l.bg, round(l.room, 1)] for l in b["lines"]],
                           "map": [[m[0], round(m[1], 1), round(m[2], 1), m[3], m[4]] for m in b["map"]]})
    rows = [index[id(item)] if isinstance(item, dict) else [n] + [round(v, 1) for v in item] for n, items in enumerate(flow) for item in items if not (isinstance(item, dict) and id(item) in gone)]
    full = [[(l.x / p["w"], l.right / p["w"]) for l in p["lines"] if len(l.t) > 12] for p in pages]
    full = [f for f in full if len(f) > 5]
    crop = [max(0, min(a for f in full for a, _ in f) - 0.035), min(1, max(z for f in full for _, z in f) + 0.035)] if len(full) > 1 else [0, 1]
    return dict(about, blocks=blocks, flow=rows, crop=[round(v, 4) for v in crop], pages=[{k: p[k] for k in ("w", "h", "img", "loose")} for p in pages])
