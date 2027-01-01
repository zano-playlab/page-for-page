"""Reads EPUB, Word, web pages, Markdown and plain text into one simple form. Standard library only.

A book is a list of blocks:
    {"k": "h1|h2|h3|p|li|quote|cap|pre|img|hr", "src": text, "em": [[start, end, "b|i|u|d|c"]], "img": path inside the archive}
"""
import html
import os
import posixpath
import re
import zipfile
from html.parser import HTMLParser
from urllib.parse import unquote


class Refuse(Exception):
    """Something the person has to know about, in plain words."""


DROP = {"rt", "rp", "script", "style", "head", "nav", "noscript", "template", "svg", "math", "form", "button", "select", "iframe", "audio", "video", "object"}
BLOCK = {"p", "div", "section", "article", "main", "aside", "header", "footer", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "li", "dl", "dt", "dd",
         "blockquote", "pre", "table", "thead", "tbody", "tr", "td", "th", "figure", "figcaption", "address", "body", "html", "center", "caption"}
INLINE = {"b": "b", "strong": "b", "i": "i", "em": "i", "cite": "i", "dfn": "i", "var": "i", "sup": "u", "sub": "d", "code": "c", "tt": "c", "kbd": "c", "a": "a"}
VOID = {"br", "img", "hr", "image", "meta", "link", "input", "col", "wbr", "base", "source", "track", "area", "embed"}


JUNK = r"display:\s*none|visually-hidden|sr-only|pg-boilerplate|bibliographical_information|notation_notes"
SITE = r"|\b(?:ambox|hatnote|navbox|infobox|sidebar|reflist|noprint|mw-editsection|breadcrumbs?|cookies?|newsletter|related-articles|social-share|share-buttons)\b"       # what stands around an article


class Blocks(HTMLParser):
    """HTML or XHTML -> blocks. Small on purpose: only what a reader needs."""

    def __init__(self, extra=(), junk=""):
        super().__init__(convert_charrefs=True)
        self.out, self.drop, self.junk = [], DROP | set(extra), re.compile(JUNK + junk)
        self.text, self.em, self.open = "", [], []
        self.kind, self.quote, self.pre, self.lists, self.skip = "p", 0, 0, [], []

    def flush(self, then=None):
        lead = len(self.text) - len(self.text.lstrip())
        src = self.text.strip("\n").rstrip() if self.pre else self.text.strip()
        if self.pre:
            lead = 0
        if re.search(r"[^\W_]", src):
            em = [[max(0, a - lead), min(len(src), z - lead), t] for a, z, t in self.em]
            if self.kind[0] == "h":
                src = src.replace("\n", " ")       # a heading may be broken over lines, but it is one heading
            linked = sum(z - a for a, z, t in em if t == "a")
            block = {"k": "pre" if self.pre else "quote" if self.quote and self.kind == "p" else self.kind, "src": src,
                     "em": [e for e in em if e[1] > e[0] and e[2] != "a"]}
            if linked > len(src) * 0.75:
                block["link"] = True
            self.out.append(block)
        elif re.fullmatch(r"\W{3,}", src):
            self.out.append({"k": "hr"})
        self.text, self.em, self.open = "", [], [[0, t] for _, t in self.open]
        if then:
            self.kind = then

    def handle_starttag(self, tag, attrs):
        tag, at = tag.split(":")[-1], dict(attrs)
        if self.skip and self.skip[0] == "p" and tag in BLOCK:       # a paragraph may end without saying so
            self.skip = []
        if self.skip:
            if tag not in VOID and tag == self.skip[0]:
                self.skip.append(tag)
            return
        look = " ".join(str(v) for v in at.values())
        if tag not in VOID and (tag in self.drop or self.junk.search(look) or "hidden" in at or at.get("epub:type") == "pagebreak"):
            self.skip.append(tag)
        elif tag == "br":
            self.text = re.sub(" $", "", self.text) + "\n"
        elif tag in ("img", "image"):
            src = at.get("src") or at.get("href") or at.get("xlink:href")
            if src:
                self.flush()
                self.out.append({"k": "img", "img": src, "alt": at.get("alt") or ""})
        elif tag == "hr":
            self.flush()
            self.out.append({"k": "hr"})
        elif tag in INLINE:
            self.open.append([len(self.text), INLINE[tag]])
        elif tag in BLOCK and tag not in ("td", "th"):
            if re.fullmatch("h[1-6]", tag):
                kind = "h" + str(min(3, int(tag[1])))
            else:
                kind = {"li": "li", "dd": "li", "figcaption": "cap", "caption": "cap", "dt": "h3"}.get(tag, "li" if self.lists and tag == "p" else "p")
            self.flush(kind)
            self.quote += tag == "blockquote"
            self.pre += tag == "pre"
            if tag in ("ul", "ol"):
                self.lists.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag.split(":")[-1] not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        tag = tag.split(":")[-1]
        if self.skip:
            if tag == self.skip[0]:
                self.skip.pop()
            return
        if tag in INLINE:
            for i in range(len(self.open) - 1, -1, -1):
                if self.open[i][1] == INLINE[tag]:
                    if len(self.text) > self.open[i][0]:
                        self.em.append([self.open[i][0], len(self.text), INLINE[tag]])
                    del self.open[i]
                    break
        elif tag in ("td", "th"):
            self.text += "\u2003"
        elif tag in BLOCK:
            self.flush("p")
            self.quote -= tag == "blockquote" and self.quote > 0
            self.pre -= tag == "pre" and self.pre > 0
            if tag in ("ul", "ol") and self.lists:
                self.lists.pop()

    def handle_data(self, data):
        if self.skip:
            return
        data = data.replace("\r", "")
        if not self.pre:
            data = re.sub(r"[ \t\n\f]+", " ", data)
            if not self.text or self.text[-1].isspace():
                data = re.sub("^ ", "", data)
        self.text += data


def blocks(markup, extra=(), junk=""):
    parser = Blocks(extra, junk)
    parser.feed(re.sub(r"<\?[\s\S]*?\?>", "", markup))
    parser.close()
    parser.flush()
    out = []
    for b in parser.out:
        if not (b["k"] == "hr" and out and out[-1]["k"] == "hr"):
            out += apart(b) if b["k"] == "p" and b["src"].count("\n") > 1 else [b]
    return out


def apart(b):
    """Some pages separate their paragraphs with line breaks. Lines of verse stay together."""
    lines = [m.span() for m in re.finditer(r"[^\n]+", b["src"]) if m.group().strip()]
    full = 20 if re.search("[\u3040-\u9fff]", b["src"]) else 55
    if sum(z - a for a, z in lines) < full * len(lines):
        return [b]
    out = []
    for a, z in lines:
        a += len(b["src"][a:z]) - len(b["src"][a:z].lstrip())
        out.append(dict(b, src=b["src"][a:z].rstrip(), em=[[max(p, a) - a, min(q, z) - a, t] for p, q, t in b["em"] if p < z and q > a]))
    return [o for o in out if re.search(r"[^\W_]", o["src"])]


def _meta(markup, *names):
    for name in names:
        m = re.search(r"<meta[^>]+(?:property|name)=[\"']" + re.escape(name) + r"[\"'][^>]*content=[\"']([^\"']+)", markup, re.I) \
            or re.search(r"<meta[^>]+content=[\"']([^\"']+)[\"'][^>]*(?:property|name)=[\"']" + re.escape(name) + r"[\"']", markup, re.I)
        if m:
            return tidy(html.unescape(m.group(1)))
    return ""


def tidy(text):
    return re.sub(r"\s+", " ", text or "").strip()


ENDS = re.compile(r"(?:references|notes|external links|see also|further reading|bibliography|einzelnachweise|weblinks|références|notes et références|脚注|参考文献|関連項目|外部リンク)(?:\s*\[.*)?", re.I)


def web_page(markup):
    """The article inside a web page, without menus and side columns."""
    title = _meta(markup, "og:title")
    if not title:
        m = re.search(r"<title[^>]*>([\s\S]*?)</title>", markup, re.I)
        title = tidy(html.unescape(m.group(1))) if m else ""
    body = None
    for tag in ("article", "main"):
        m = re.search(r"<%s[\s>][\s\S]*</%s>" % (tag, tag), markup, re.I)
        if m and len(re.sub(r"<[^>]+>", "", m.group()).strip()) > 800:
            body = m.group()
            break
    picked = body is not None
    if not picked:
        m = re.search(r"<body[\s\S]*</body>", markup, re.I)
        body = m.group() if m else markup
    body = re.sub(r"<sup[^>]*class=[\"'][^\"']*(?:reference|footnote)[^\"']*[\"'][\s\S]*?</sup>", "", body, flags=re.I)
    out = blocks(body, ("aside", "footer") if picked else ("aside", "footer", "header"), SITE)
    if not picked:
        out = [b for b in out if b["k"] != "li" or len(b["src"]) > 60]
    # menus, language lists, [edit]
    out = [b for b in out if not b.get("src") or not (b.get("link") and len(b["src"]) < 80 and b["k"][0] != "h") and not re.fullmatch(r"\[[^\]]{1,16}\]", b["src"])]
    tail = next((i for i, b in enumerate(out) if b["k"][0] == "h" and b["k"] != "hr" and i > len(out) * 0.3 and ENDS.fullmatch(b["src"])), 0)
    if tail:
        out = out[:tail]
    begins = next((i for i, b in enumerate(out) if b["k"] == "p" and len(b["src"]) > (40 if re.search("[\u3040-\u9fff]", b["src"]) else 90)), 0)
    out = [b for i, b in enumerate(out) if i >= begins or not b.get("src") or b["k"][0] == "h" or len(b["src"]) > 50 or re.search(r"[.!?。！？]$", b["src"])]
    first = next((b["src"] for b in out if b["k"] == "h1"), "")
    return {"title": first if first and first in title else title or first, "author": _meta(markup, "author", "article:author"), "blocks": out, "files": {}}


def epub(path):
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        text = lambda name: z.read(name).decode("utf-8", "replace")
        if "META-INF/container.xml" not in names:
            raise Refuse("This is not an EPUB.")
        if "META-INF/rights.xml" in names or "META-INF/sinf.xml" in names or (
                "META-INF/encryption.xml" in names and re.search(r"URI=[\"'][^\"']+\.x?html?[\"']", text("META-INF/encryption.xml"))):
            raise Refuse("This book is copy-protected (DRM), so its text cannot be read.")
        opf_path = html.unescape(re.search(r"full-path=[\"']([^\"']+)", text("META-INF/container.xml")).group(1))
        opf, root = text(opf_path), posixpath.dirname(opf_path)

        def meta(tag):
            m = re.search(r"<dc:%s[^>]*>([\s\S]*?)</dc:%s>" % (tag, tag), opf, re.I)
            return tidy(html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))) if m else ""
        items = {}
        for m in re.finditer(r"<(?:opf:)?item\s([^>]+)>", opf):
            at = {k: html.unescape(v) for k, v in re.findall(r"([\w:-]+)=[\"']([^\"']*)", m.group(1))}
            items[at.get("id")] = at
        out, files = [], {}
        for m in re.finditer(r"<(?:opf:)?itemref\s[^>]*idref=[\"']([^\"']+)", opf):
            item = items.get(html.unescape(m.group(1)))
            if not item or "html" not in item.get("media-type", "") or re.search(r"\bnav\b", item.get("properties", "")):
                continue
            name = posixpath.normpath(posixpath.join(root, unquote(item["href"])))
            if name not in names:
                continue
            fresh = []
            for b in blocks(text(name)):
                if b["k"] == "img":
                    pic = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(b["img"].split("#")[0])))
                    if pic not in names:
                        continue
                    files[pic] = z.read(pic)
                    b["img"] = pic
                fresh.append(b)
            if fresh:
                fresh[0]["top"] = True             # a chapter file starts here
                out += fresh
        return {"title": meta("title"), "author": meta("creator"), "blocks": out, "files": files}


def word(path):
    """A .docx: headings, paragraphs, lists, bold and italic."""
    with zipfile.ZipFile(path) as z:
        doc = z.read("word/document.xml").decode("utf-8")
        styles = z.read("word/styles.xml").decode("utf-8") if "word/styles.xml" in z.namelist() else ""
    level = {}
    for m in re.finditer(r"<w:style [^>]*w:styleId=\"([^\"]+)\"[\s\S]*?</w:style>", styles):
        name = re.search(r"<w:name w:val=\"([^\"]+)\"", m.group())
        h = name and re.match(r"(?:heading (\d)|(title))$", name.group(1), re.I)
        if h:
            level[m.group(1)] = min(3, int(h.group(1) or 1))
    out = []
    for m in re.finditer(r"<w:p[ >][\s\S]*?</w:p>", doc):
        text, em = "", []
        for run in re.finditer(r"<w:r[ >][\s\S]*?</w:r>", m.group()):
            piece = "".join(html.unescape(t.group(1)) if t.group(1) is not None else "\n" if t.group(2) else " "
                            for t in re.finditer(r"<w:t(?: [^>]*)?>([^<]*)</w:t>|<w:(br|cr)\b|<w:tab\b", run.group()))
            props = (re.search(r"<w:rPr>([\s\S]*?)</w:rPr>", run.group()) or [None, ""])[1]
            for tag, name in (("b", "b"), ("i", "i")):
                if re.search(r"<w:%s(?: w:val=\"(?:1|true)\")?/>" % tag, props) and piece.strip():
                    if em and em[-1][2] == name and em[-1][1] == len(text):
                        em[-1][1] += len(piece)
                    else:
                        em.append([len(text), len(text) + len(piece), name])
            text += piece
        lead, src = len(text) - len(text.lstrip()), text.strip()
        if not re.search(r"[^\W_]", src):
            continue
        style = re.search(r"<w:pStyle w:val=\"([^\"]+)\"", m.group())
        kind = "h%d" % level[style.group(1)] if style and style.group(1) in level else "li" if "<w:numPr>" in m.group() else "p"
        em = [[max(0, a - lead), min(len(src), b - lead), t] for a, b, t in em]
        if kind == "p" and len(src) < 90 and any(t == "b" and a == 0 and b >= len(src) - 1 for a, b, t in em):
            kind, em = "h2", []
        out.append({"k": kind, "src": src, "em": [e for e in em if e[1] > e[0]]})
    return {"title": next((b["src"] for b in out if b["k"][0] == "h"), ""), "author": "", "blocks": out, "files": {}}


def decode(data):
    """Old text files come in many encodings."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        pass
    best, score = data.decode("utf-8", "replace"), None
    for name in ("shift_jis", "euc_jp", "gb18030", "big5", "euc_kr", "cp1252"):
        text = data.decode(name, "replace")
        s = 50 * len(re.findall("[\ufffd\u0080-\u009f\ue000-\uf8ff]", text)) + len(re.findall("[\uff61-\uff9f]", text))
        if score is None or s < score:
            best, score = text, s
    return best


def aozora(text):
    """Aozora Bunko, the free library of Japanese literature: readings are 言《い》, headings ［＃「一」は中見出し］."""
    lines = re.sub(r"\r\n?", "\n", text).split("\n")
    bars = [i for i, l in enumerate(lines) if re.fullmatch("-{20,}", l)]
    head = [tidy(l) for l in lines[:bars[0] if bars else 0] if tidy(l)]
    end = next((i for i, l in enumerate(lines) if l.startswith("底本：")), len(lines))
    out = [{"k": "h1", "src": head[0], "em": []}] if head else []
    for l in lines[bars[1] + 1 if len(bars) > 1 else 0:end]:
        size = re.search(r"［＃[^］]*?(大|中|小)見出し］", l)
        l = re.sub(r"※［＃「([^」]{1,3})」[^］]*］", r"\1", l)
        src = tidy(re.sub(r"《[^》]*》", "", re.sub(r"［＃[^］]*］", "", l).replace("｜", "")))
        if re.search(r"[^\W_]", src):
            out.append({"k": {"大": "h1", "中": "h2", "小": "h3"}[size.group(1)] if size else "p", "src": src, "em": []})
    return {"title": head[0] if head else "", "author": head[-1] if len(head) > 1 else "", "blocks": out, "files": {}}


def _inline(src):
    """**bold**, *italic* and `code` of Markdown."""
    text, em, at = "", [], 0
    src = re.sub(r"!?\[([^\]]*)\]\([^)\s]*(?: \"[^\"]*\")?\)", r"\1", src)
    for m in re.finditer(r"(\*\*|__)(?=\S)(.+?)(?<=\S)\1|(?<![\w*])([*_])(?=\S)(.+?)(?<=\S)\3(?![\w*])|`([^`]+)`", src):
        text += src[at:m.start()]
        a, piece = len(text), m.group(2) or m.group(4) or m.group(5)
        text += piece
        em.append([a, len(text), "b" if m.group(1) else "i" if m.group(3) else "c"])
        at = m.end()
    return text + src[at:], em


def text_file(text, markdown=False):
    text = re.sub(r"\r\n?", "\n", text)
    if re.search(r"《[^》]{1,30}》", text) and "［＃" in text and re.search(r"(?m)^-{20,}$", text):
        return aozora(text)
    m = re.search(r"\*\*\* ?START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n", text)       # the licence before and after belongs to the file, not to the book
    title = author = ""
    if m:
        t, a = re.search(r"(?m)^Title: (.+)$", text[:m.start()]), re.search(r"(?m)^Author: (.+)$", text[:m.start()])
        title, author = tidy(t.group(1)) if t else "", tidy(a.group(1)) if a else ""
        text = re.split(r"\*\*\* ?END OF (?:THE|THIS) PROJECT GUTENBERG", text[m.end():])[0]
    wrapped = len(re.findall(r"[^\n]{50,}\n(?=\S)", text)) > 10
    pieces = re.split(r"\n\s*\n+", text)
    if not wrapped and not markdown:
        pieces = [l for p in pieces for l in p.split("\n")]
    out = []
    for p in pieces:
        head = markdown and re.match(r"(#{1,6})\s+(.*)", p.strip())
        if markdown and not head and re.match(r"\s*([-*+]|\d+[.)])\s", p):
            for item in re.split(r"\n(?=\s*(?:[-*+]|\d+[.)])\s)", p):
                src, em = _inline(tidy(re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", item)))
                out.append({"k": "li", "src": src, "em": em})
            continue
        short = [l for l in p.split("\n") if l.strip()]
        verse = wrapped and len(short) > 1 and all(len(l) < 55 for l in short) and sum(l.startswith((" ", "\t")) for l in short) > len(short) / 2
        src, em = _inline(tidy(head.group(2) if head else re.sub(r"(?m)^\s*>\s?", "", p))) if markdown else ("\n".join(l.strip() for l in short) if verse else tidy(p), [])
        kind = "h%d" % min(3, len(head.group(1))) if head else "quote" if markdown and p.lstrip().startswith(">") else "p"
        if not markdown and kind == "p" and len(src) < 60 and re.match(r"(?:chapter|part|book|act|scene|kapitel|teil|chapitre|capítulo|capitolo|第.{1,5}[章話回部])\b|[IVXLC]+\.?(?:\s|$)", src, re.I) and not re.search(r"[.!?]$", src[3:]):
            kind = "h2"
        out.append({"k": kind, "src": src, "em": em})
    out = [b for b in out if re.search(r"[^\W_]", b["src"])]
    if title and out and out[0]["src"] == title:
        out[0]["k"] = "h1"
    return {"title": title or next((b["src"] for b in out if b["k"][0] == "h"), ""), "author": author, "blocks": out, "files": {}}


def read(path):
    """Decided by what is inside the file; the name only breaks ties."""
    with open(path, "rb") as f:
        head = f.read(4096)
    ext = os.path.splitext(path)[1].lower()
    if b"%PDF-" in head[:1024]:
        return None                                # pdf.py takes over
    if head[60:68] == b"BOOKMOBI" or head.startswith((b"\xeaDRMION", b"CONT\x02")) or ext in (".azw", ".azw3", ".kfx", ".mobi"):
        raise Refuse("This is a Kindle file. Its text cannot be read; an EPUB or a PDF of the same book can.")
    if head.startswith(b"PK\x03\x04"):
        if not zipfile.is_zipfile(path):
            raise Refuse("This file is damaged.")
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            if "META-INF/container.xml" in names:
                return epub(path)
            if "word/document.xml" in names:
                return word(path)
            inner = sorted((n for n in names if n.lower().endswith((".txt", ".md", ".html", ".htm")) and "__MACOSX" not in n), key=lambda n: -z.getinfo(n).file_size)
            if inner:                              # one book in a ZIP, with a note or two beside it
                data = decode(z.read(inner[0]))
                return web_page(data) if inner[0].lower().endswith(("html", "htm")) else text_file(data, inner[0].lower().endswith(".md"))
        raise Refuse("Nothing readable was found in this ZIP file.")
    if head.startswith((b"\x89PNG", b"\xff\xd8\xff", b"GIF8", b"II*\0", b"MM\0*")) or head[8:12] == b"WEBP":
        raise Refuse("This is a picture. Look at it, write its text into a .md file, and open that file instead.")
    with open(path, "rb") as f:
        data = f.read()
    text = decode(data)
    if text.count("\0") + len(re.findall("[\x01-\x08\x0e-\x1f\ufffd]", text)) > len(text) * 0.005 or data.startswith((b"{\\rtf", b"\xd0\xcf\x11\xe0")):
        raise Refuse("This kind of file cannot be read. A PDF, a .docx or a text file made from it can.")
    if ext in (".html", ".htm", ".xhtml") or re.match(r"\s*(?:<\?xml[^>]*>\s*)?<(?:!doctype html|html)", text, re.I):
        return web_page(text)
    return text_file(text, ext in (".md", ".markdown"))
