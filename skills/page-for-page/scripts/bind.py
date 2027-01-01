"""Binds a book and its translation into one web page that needs nothing else: no network, no server, no AI."""
import base64
import html
import json
import os
import re

import language

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
WORDS = {                                          # the few words on the page itself, in the language of the reader
    "en": ("Contents", "Smaller", "Larger", "Not translated yet", "Pages", "Text", "Page"),
    "ja": ("目次", "小さく", "大きく", "まだ訳していません", "紙面", "文章", "ページ"),
    "zh": ("目录", "缩小", "放大", "尚未翻译", "版面", "文字", "页"),
    "ko": ("차례", "작게", "크게", "아직 번역하지 않았습니다", "지면", "글", "쪽"),
    "de": ("Inhalt", "Kleiner", "Größer", "Noch nicht übersetzt", "Seiten", "Text", "Seite"),
    "fr": ("Table des matières", "Plus petit", "Plus grand", "Pas encore traduit", "Pages", "Texte", "Page"),
    "es": ("Índice", "Más pequeño", "Más grande", "Aún sin traducir", "Páginas", "Texto", "Página"),
    "it": ("Indice", "Più piccolo", "Più grande", "Non ancora tradotto", "Pagine", "Testo", "Pagina"),
    "pt": ("Índice", "Menor", "Maior", "Ainda não traduzido", "Páginas", "Texto", "Página"),
    "nl": ("Inhoud", "Kleiner", "Groter", "Nog niet vertaald", "Pagina’s", "Tekst", "Pagina"),
    "ru": ("Содержание", "Мельче", "Крупнее", "Ещё не переведено", "Страницы", "Текст", "Страница"),
}
WORDS["zh-tw"] = WORDS["zh-hk"] = WORDS["zh-hant"] = ("目錄", "縮小", "放大", "尚未翻譯", "版面", "文字", "頁")
STILL = {                                          # stands on the page only where its script does not run, as in the Files app of an iPad
    "en": "Nothing lights up in this preview. Open the page in a browser. If you want to read on an iPad or another tablet, tell your AI: it shows a QR code that opens the page there.",
    "ja": "このプレビューでは、選んでも対応する語が光りません。ブラウザで開いてください。iPadなどのタブレットで読むときは、AIに「iPadで読みたい」と伝えると、開くためのQRコードを出します。",
    "zh": "在此预览中点选词句不会高亮。请用浏览器打开。想在 iPad 等平板上阅读时，告诉 AI“我想在 iPad 上读”，它会给出可以打开页面的二维码。",
    "ko": "이 미리보기에서는 단어를 눌러도 대응하는 표현이 강조되지 않습니다. 브라우저에서 여세요. iPad 같은 태블릿으로 읽으려면 AI에 “iPad로 읽고 싶어”라고 말하세요. 페이지를 여는 QR 코드를 보여 줍니다.",
    "de": "In dieser Vorschau leuchtet nichts auf. Öffne die Seite in einem Browser. Wenn du auf einem iPad oder einem anderen Tablet lesen willst, sag es deiner KI: Sie zeigt einen QR-Code, der die Seite dort öffnet.",
    "fr": "Dans cet aperçu, rien ne s’allume. Ouvrez la page dans un navigateur. Si vous voulez lire sur un iPad ou une autre tablette, dites-le à votre IA : elle affiche un code QR qui ouvre la page sur la tablette.",
    "es": "En esta vista previa no se ilumina nada. Abre la página en un navegador. Si quieres leer en un iPad u otra tableta, díselo a tu IA: mostrará un código QR que abre la página allí.",
    "it": "In questa anteprima non si illumina nulla. Apri la pagina in un browser. Se vuoi leggere su un iPad o un altro tablet, dillo alla tua IA: mostrerà un codice QR che apre lì la pagina.",
    "pt": "Nesta prévia, nada se ilumina. Abra a página em um navegador. Se quiser ler em um iPad ou outro tablet, avise a sua IA: ela mostra um código QR que abre a página lá.",
    "nl": "In deze voorvertoning licht niets op. Open de pagina in een browser. Wil je op een iPad of een andere tablet lezen, zeg dat dan tegen je AI: die toont een QR-code die de pagina daar opent.",
    "ru": "В режиме предпросмотра ничего не подсвечивается. Откройте страницу в браузере. Чтобы читать на iPad или другом планшете, скажите об этом ИИ: он покажет QR-код, по которому страница откроется на планшете.",
}
STILL["zh-tw"] = STILL["zh-hk"] = STILL["zh-hant"] = "在此預覽中點選詞句不會標示對應處。請用瀏覽器開啟。想在 iPad 等平板上閱讀時，告訴 AI「我想在 iPad 上讀」，它會給出可以開啟頁面的 QR 碼。"
TAG = {"b": "b", "i": "i", "u": "sup", "d": "sub", "c": "code"}


def words_of(lang):
    return WORDS.get(lang) or WORDS.get(language.base(lang)) or WORDS["en"]


def still(lang):
    """The note for a viewer that shows the page without running it. The page takes it away before it is drawn."""
    key = next((k for k in (lang.lower(), language.base(lang)) if k in STILL), "en")
    return '<p id="still" lang="%s">%s</p><script>document.getElementById("still").remove()</script>' % (key, html.escape(STILL[key], quote=False))


def gap_note(lang):
    """Stands in a paragraph where sentences are not translated yet."""
    rtl = language.base(lang) in ("ar", "fa", "he", "ur")                                 # an English note at the front must not turn the paragraph round
    return ("\u200f" if rtl else "") + "[" + words_of(lang)[3] + "]"


def asset(name):
    with open(os.path.join(ASSETS, name), encoding="utf-8") as f:
        return f.read()


def rich(text, em):
    """Text with its bold and italic stretches, as HTML."""
    if not em:
        return html.escape(text, quote=False)
    cuts = sorted({0, len(text)} | {p for a, z, _ in em for p in (a, z) if 0 <= p <= len(text)})
    out = []
    for a, z in zip(cuts, cuts[1:]):
        tags = [TAG[t] for t in dict.fromkeys(t for p, q, t in em if p <= a and z <= q)]
        out.append("".join("<%s>" % t for t in tags) + html.escape(text[a:z], quote=False) + "".join("</%s>" % t for t in reversed(tags)))
    return "".join(out)


def units(text):
    """Browsers count some characters (rare kanji, emoji) as two. -> a function that turns our places into theirs."""
    wide = [i for i, c in enumerate(text) if ord(c) > 0xFFFF]
    return (lambda p: p + sum(1 for w in wide if w < p)) if wide else (lambda p: p)


def script(name, data):
    return '<script type="application/json" id="%s">%s</script>' % (name, json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"))


def picture(path):
    with open(path, "rb") as f:
        data = f.read()
    kind = "svg+xml" if b"<svg" in data[:2000] else "png" if data[:4] == b"\x89PNG" else "gif" if data[:3] == b"GIF" else "webp" if data[8:12] == b"WEBP" else "jpeg"
    return "data:image/%s;base64,%s" % (kind, base64.b64encode(data).decode())


def compose(book, b, i, done):
    """The translation of one paragraph, put together from its sentences.

    done: (paragraph, sentence) -> (translation, emphasis, links). -> text or None, emphasis, the sentences and what ties them.
    Where sentences are missing a note says so: one for each run of them, and one for each line of verse.
    """
    to = book["to"]
    text, em, tied, gap_before = b["src"][:b["s"][0][0]], [], [], False                   # the number of a list item
    lead = len(text)
    for k, (a, z) in enumerate(b["s"]):
        gap = "" if not k else "\n" if "\n" in b["src"][b["s"][k - 1][1]:a] else " " if language.spaced(to) else ""
        if (i, k) not in done:
            if not gap_before or gap == "\n":
                text += (gap if len(text) > lead else "") + gap_note(to)
            gap_before = True
            continue
        gap_before = False
        dst, marks, links = done[i, k]
        text += gap if len(text) > lead and dst else ""
        at = len(text)
        text += dst
        em += [[p + at, q + at, t] for p, q, t in marks]
        tied.append([[a, z], [at, len(text)], [[[[p + a, q + a] for p, q in there], [[p + at, q + at] for p, q in here]] for there, here in links]])
    if not tied:
        return None, [], []
    return text, em, tied


class Rows:
    """Every paragraph as a row: the original on the left, the translation on the right."""

    def __init__(self, book, done, folder):
        self.book, self.done, self.folder = book, done, folder
        self.html, self.ties, self.heads = [], [], []

    def add(self, kind, left, right, tie=None, more=""):
        self.html.append('<div class="row %s"%s>%s%s</div>' % (kind, more, left, right))
        self.ties.append(tie)

    def cell(self, side, inner, cls=""):
        return '<p data-side="%d" lang="%s" dir="auto"%s>%s</p>' % (side, self.book["to"] if side else self.book["from"], ' class="%s"' % cls if cls else "", inner)

    def picture(self, b):
        self.add("img", '<div><img src="%s" alt="%s"></div>' % (picture(os.path.join(self.folder, b["img"])), html.escape(b.get("alt", ""))), '<div class="same"><img class="same" alt=""></div>')

    def crop(self, n, x, y, w, h):
        page = self.book["pages"][n]
        style = "width:min(100%%,%.0fpx);aspect-ratio:%.1f/%.1f;background-position:%.3f%% %.3f%%;background-size:%.2f%% auto" % (
            w * 1.5, w, h, 100 * x / max(0.01, page["w"] - w), 100 * y / max(0.01, page["h"] - h), 100 * page["w"] / w)
        self.add("fig", *['<div%s><div class="crop" data-p="%d" style="%s"></div></div>' % (cls, n, style) for cls in ("", ' class="same"')])

    def text(self, i, b):
        src, look = rich(b["src"], b.get("em")), b["k"] + (" own" if b["k"] == "li" and language.MARK.match(b["src"]) else "")       # a list item that brings its own bullet
        text, em, tied = compose(self.book, b, i, self.done) if b["s"] else (b["src"], b.get("em"), [])      # nothing to translate: numbers, stars
        if text is None:
            self.add(look, self.cell(0, src), self.cell(1, words_of(self.book["to"])[3], "todo"))
        else:
            here, there = units(b["src"]), units(text)
            tie = [[[here(p) for p in s], [there(p) for p in t], [[[[here(p) for p in q] for q in x], [[there(p) for p in q] for q in y]] for x, y in links]] for s, t, links in tied]
            self.add(look, self.cell(0, src), self.cell(1, rich(text, em)), tie or None)
        if b["k"] in ("h1", "h2"):
            self.heads.append((len(self.html) - 1, b["k"], re.sub(r"\s+", " ", text or b["src"])))


def page(book, done, folder):
    say = words_of(book["to"])
    rows, blocks, of = Rows(book, done, folder), book["blocks"], {}
    sheets = book.get("pages")
    if sheets:                                     # a PDF: paragraphs, with figures cut out of the pages between them
        before = -1
        for item in book["flow"]:
            n = blocks[item]["frames"][0]["p"] if isinstance(item, int) else item[0]
            if n > before:
                rows.add("pn", "<p>%d</p>" % (n + 1), '<p class="same">%d</p>' % (n + 1), None, ' data-p="%d"' % n)
                before = n
            if isinstance(item, int):
                of[item] = len(rows.html)
                rows.text(item, blocks[item])
            else:
                rows.crop(*item)
    else:
        for i, b in enumerate(blocks):
            if b["k"] == "hr":
                rows.add("hr", "<div><hr></div>", '<div class="same"><hr></div>')
            elif b["k"] == "img":
                rows.picture(b)
            else:
                rows.text(i, b)
    shown, extra = len(rows.html), ""
    if sheets:                                     # what stands in tables and figures is read on the page itself
        heads = list(rows.heads)
        for i, b in enumerate(blocks):
            if i not in of:
                of[i] = len(rows.html)
                rows.text(i, b)
        rows.heads = heads
        looks = [dict({k: b[k] for k in ("k", "size", "bold", "center", "cell", "frames", "lines")}, row=of[i], map=[[m[0], m[1], m[2], units(b["src"])(m[3]), units(b["src"])(m[4])] for m in b["map"]]) for i, b in enumerate(blocks)]
        extra = '<div id="beside" hidden>\n%s\n</div>\n%s\n' % ("\n".join(rows.html[shown:]), script("sheets", {"pages": [{k: p[k] for k in ("w", "h", "loose")} for p in sheets], "crop": book["crop"], "blocks": looks}))
        extra += "\n".join('<script type="text/plain" class="page">%s</script>' % picture(os.path.join(folder, p["img"])).split(",", 1)[1] for p in sheets)
    heads = rows.heads if len(rows.heads) <= 80 else [h for h in rows.heads if h[1] == "h1"] or rows.heads
    bar = ""
    if len(heads) > 1:
        deep = any(h[1] == "h1" for h in heads[1:])
        bar += '<select id="contents" aria-label="%s">%s</select>' % (say[0], "".join('<option value="%d">%s</option>' % (at, ("\u2003" if kind == "h2" and deep else "") + html.escape(text[:80])) for at, kind, text in heads))
    if sheets:
        bar += '<form id="jump"><input id="at" inputmode="numeric" autocomplete="off" aria-label="%s">/ %d</form><button data-mode="pages">%s</button><button data-mode="text">%s</button>' % (say[6], len(sheets), say[4], say[5])
    bar += '<button class="size" data-by="-1" aria-label="%s">−</button><button class="size" data-by="1" aria-label="%s">＋</button>' % (say[1], say[2])
    title = html.escape(book["title"])
    # The HTML carries a copy of the reader. Its license applies to the software.
    with open(os.path.join(ASSETS, "..", "LICENSE"), encoding="utf-8") as f:
        notice = f.read().strip()
    return """<!DOCTYPE html>
<html lang="%s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data: blob:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>%s</title>
<style>
%s</style>
</head>
<body>
<header><b>%s</b>%s</header>
%s
<div id="answer" lang="%s" aria-live="polite"></div>
%s<main>
%s
</main>
%s%s
<script type="module">
%s</script>
</body>
</html>
<!--
Page for Page reader software
%s
-->
""" % (book["to"], title, asset("reader.css"), title, bar, still(book["to"]), book["to"], '<div id="desk" hidden></div>\n' if sheets else "", "\n".join(rows.html[:shown]), extra,
       script("tied", {"title": book["title"], "tied": rows.ties}), asset("reader.js") + (asset("pages.js") if sheets else ""), notice)
