"""python3 -m unittest discover tests        (needs nothing but Python; the PDF tests run when pypdfium2 and Pillow are there)"""
import contextlib
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "page-for-page")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import bind
import reader
import language
import marks
import sources

try:
    import pdf
except sources.Refuse:
    pdf = None

STORY = """The Lamp

The lamp went out at nine. *Nobody* got up to light it again.

“Is it the oil?” asked Mr. Hale. “Or is it the wind?”

However, the lamp was lit again, and the old lamp shone brighter than the new one.
"""


def run(*args):
    """A command as an AI would give it. -> what it printed, how it ended"""
    out, err, argv = io.StringIO(), io.StringIO(), sys.argv
    sys.argv = ["reader.py", *map(str, args)]
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            reader.main()
    except SystemExit as e:
        return out.getvalue() + err.getvalue(), e.code
    finally:
        sys.argv = argv


class Language(unittest.TestCase):
    def cut(self, text):
        return [text[a:z] for a, z in language.sentences(text)]

    def test_detect(self):
        for lang, text in {
            "en": "It was the best of times, it was the worst of times, it was the age of wisdom.",
            "de": "Als Gregor Samsa eines Morgens aus unruhigen Träumen erwachte, fand er sich in seinem Bett.",
            "fr": "Longtemps, je me suis couché de bonne heure. Parfois, à peine ma bougie éteinte, mes yeux se fermaient.",
            "ja": "吾輩は猫である。名前はまだ無い。", "zh": "子曰：学而时习之，不亦说乎？有朋自远方来，不亦乐乎？", "ko": "나는 오늘 아침에 일찍 일어났다.",
            "ru": "Все счастливые семьи похожи друг на друга, каждая несчастливая семья несчастлива по-своему.",
            "vi": "Tất cả mọi người đều sinh ra tự do và bình đẳng về nhân phẩm và các quyền.",
        }.items():
            self.assertEqual(language.detect(text), lang)

    def test_sentences(self):
        self.assertEqual(self.cut("Mr. Hale sat down. He was tired."), ["Mr. Hale sat down.", "He was tired."])
        self.assertEqual(self.cut("“Is it?” he asked. “Yes!”"), ["“Is it?” he asked.", "“Yes!”"])
        self.assertEqual(self.cut("「はい。」と言った。雨が降っていた。"), ["「はい。」と言った。", "雨が降っていた。"])
        self.assertEqual(self.cut("Chapter II. The Pool of Tears"), ["Chapter II. The Pool of Tears"])
        self.assertEqual(self.cut("Take x1, . . . , xn. Then add."), ["Take x1, . . . , xn.", "Then add."])
        self.assertEqual(self.cut("DIE\nVERWANDLUNG"), ["DIE\nVERWANDLUNG"])
        self.assertEqual(self.cut("Roses are red,\nviolets are blue."), ["Roses are red,", "violets are blue."])


class Marks(unittest.TestCase):
    SRC = "The old man put his hat on, and the old dog got up too."

    def read(self, line):
        text, links, lost = marks.read(line, self.SRC)
        return text, [([self.SRC[a:z] for a, z in there], [text[a:z] for a, z in here]) for there, here in links], lost

    def test_read(self):
        text, links, lost = self.read("[老|old][人|man]が[帽子|hat]を[かぶる|put & on][と|and]、[老|old#2][犬|dog][も|too][起き上がった|got up]。")
        self.assertEqual(text, "老人が帽子をかぶると、老犬も起き上がった。")
        self.assertIn((["put", "on"], ["かぶる"]), links)
        self.assertEqual(lost, [])

    def test_which_one(self):
        _, links, _ = marks.read("[老犬|old#2 & dog]", self.SRC)
        self.assertEqual(links[0][0][0], [self.SRC.rindex("old"), self.SRC.rindex("old") + 3])
        _, links, _ = marks.read("[老|old][人|man]と[老|old][犬|dog]", self.SRC)                     # not said, but clear from the neighbours
        self.assertEqual([l[0][0][0] for l in links], [4, 8, 36, 40])
        self.assertEqual(marks.read("[売って|sold#2]", "It’s sold, I tell you—sold and gone.")[1], [[[[22, 26]], [[0, 3]]]])             # a dash is no hyphen

    def test_not_there(self):
        self.assertEqual(self.read("[猫|cat]")[2], ["cat"])
        self.assertEqual(self.read("[人|ma]")[2], ["ma"])                                             # half a word is no word

    def test_unmarked(self):
        _, links, _ = marks.read("[人|man]が[帽子|hat]を", self.SRC)
        self.assertEqual(marks.unmarked(self.SRC, links, "en"), (8, ["old", "put", "old", "dog", "got", "too"]))


class Sources(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def file(self, name, data):
        path = os.path.join(self.dir, name)
        with open(path, "wb") as f:
            f.write(data if isinstance(data, bytes) else data.encode("utf-8"))
        return path

    def pack(self, name, files):
        path = os.path.join(self.dir, name)
        with zipfile.ZipFile(path, "w") as z:
            for n, data in files.items():
                z.writestr(n, data)
        return path

    def epub(self, **more):
        page = "<html><head><title>x</title></head><body><h2>One</h2><p>It <i>rained</i> all <b>day</b>.</p><p><img src='../pic/a.png'/></p></body></html>"
        return self.pack("book.epub", dict({
            "META-INF/container.xml": "<container><rootfiles><rootfile full-path='O/c.opf'/></rootfiles></container>",
            "O/c.opf": "<package><metadata><dc:title>Rain</dc:title><dc:creator>A. Poe</dc:creator></metadata><manifest><item id='a' href='t/a.xhtml' media-type='application/xhtml+xml'/></manifest>"
                       "<spine><itemref idref='a'/></spine></package>",
            "O/t/a.xhtml": page, "O/pic/a.png": b"\x89PNG\r\n"}, **more))

    def test_epub(self):
        b = sources.read(self.epub())
        self.assertEqual((b["title"], b["author"]), ("Rain", "A. Poe"))
        self.assertEqual([x["k"] for x in b["blocks"]], ["h2", "p", "img"])
        self.assertEqual(b["blocks"][1]["em"], [[3, 9, "i"], [14, 17, "b"]])
        self.assertIn("O/pic/a.png", b["files"])

    def test_protected(self):
        with self.assertRaises(sources.Refuse):
            sources.read(self.epub(**{"META-INF/rights.xml": "<rights/>"}))
        with self.assertRaises(sources.Refuse):
            sources.read(self.file("book.azw3", b"\0" * 60 + b"BOOKMOBI"))

    def test_web_page(self):
        text = "A long enough paragraph about tea, with everything one could wish to know about it, and then some more. "
        b = sources.read(self.file("tea.html", "<html><head><title>Tea | Site</title></head><body><nav><a href=x>Home</a></nav><h1>Tea</h1><p>%s</p><script>no()</script><footer><p>All rights</p></footer></body></html>" % (text * 2)))
        self.assertEqual([x["k"] for x in b["blocks"]], ["h1", "p"])
        self.assertEqual(b["title"], "Tea")
        self.assertEqual([x["src"] for x in sources.blocks("<p hidden>no<p>yes<div class='sr-only'>no<div>no</div></div><p>yes")], ["yes", "yes"])

    def test_markdown(self):
        b = sources.read(self.file("a.md", "# Tea\n\nIt is *hot* and **good**.\n\n- one\n- two\n\n> Said once.\n"))
        self.assertEqual([(x["k"], x["src"]) for x in b["blocks"]], [("h1", "Tea"), ("p", "It is hot and good."), ("li", "one"), ("li", "two"), ("quote", "Said once.")])

    def test_aozora(self):
        rule = "-" * 40
        text = "鼻\n芥川龍之介\n\n%s\n《》：ルビ\n%s\n［＃３字下げ］一［＃「一」は中見出し］\n\n　禅智内供《ぜんちないぐ》の鼻と云えば、｜池の尾《いけのお》で知らない者はない。\n\n底本：「全集」\n" % (rule, rule)
        b = sources.read(self.file("hana.txt", text.encode("shift_jis")))
        self.assertEqual((b["title"], b["author"]), ("鼻", "芥川龍之介"))
        self.assertEqual([(x["k"], x["src"]) for x in b["blocks"]], [("h1", "鼻"), ("h2", "一"), ("p", "禅智内供の鼻と云えば、池の尾で知らない者はない。")])

    def test_word(self):
        doc = "<w:document><w:body><w:p><w:pPr><w:pStyle w:val=\"T1\"/></w:pPr><w:r><w:t>Tea</w:t></w:r></w:p><w:p><w:r><w:t xml:space=\"preserve\">It is </w:t></w:r><w:r><w:rPr><w:i/></w:rPr><w:t>hot</w:t></w:r></w:p></w:body></w:document>"
        b = sources.read(self.pack("a.docx", {"word/document.xml": doc, "word/styles.xml": "<w:styles><w:style w:type=\"paragraph\" w:styleId=\"T1\"><w:name w:val=\"heading 1\"/></w:style></w:styles>"}))
        self.assertEqual([(x["k"], x["src"], x["em"]) for x in b["blocks"]], [("h1", "Tea", []), ("p", "It is hot", [[6, 9, "i"]])])


class Work(unittest.TestCase):
    """From a text file to the finished page, as an AI would go about it."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.folder = os.path.join(self.dir, "lamp-ja")
        with open(os.path.join(self.dir, "lamp.md"), "w", encoding="utf-8") as f:
            f.write("# " + STORY)
        out, code = run("open", os.path.join(self.dir, "lamp.md"), "--to", "Japanese", "--out", self.folder)
        self.assertEqual(code, 0, out)

    def write(self, kind, text, mode="w"):
        with open(os.path.join(self.folder, kind, "01.txt"), mode, encoding="utf-8") as f:
            f.write(text)

    TRANSLATION = "1\tランプ\n2\tランプは九時に消えた。\n3\t*だれも*また灯そうと立ち上がらなかった。\n4\t「油のせいかな」とヘイル氏が尋ねた。\n5\t「それとも風か」\n6\tけれどもランプはまた灯され、古いランプは新しいのより明るく輝いた。\n"

    def page(self):
        with open(os.path.join(self.folder, "lamp-ja.html"), encoding="utf-8") as f:
            return f.read()

    def test_show(self):
        out, code = run("show", self.folder, 1)
        self.assertIn("2\tThe lamp went out at nine.\n3\t*Nobody* got up to light it again.\n\n4\t“Is it the oil?” asked Mr. Hale.\n", out)
        self.assertEqual(run("show", self.folder, 9)[1], 2)

    def test_missing_line(self):
        self.write("translation", self.TRANSLATION.replace("5\t", "50\t"))
        out, code = run("pairs", self.folder, 1)
        self.assertIn("no translation yet: 5.", out)
        self.assertIn("5\t“Or is it the wind?”", out)
        self.assertIn("6\tHowever", out)

    def test_unnumbered_continuation_cannot_disappear(self):
        self.write("translation", "1\t灯り\n続きの行\n")
        out, code = run("build", self.folder, 1)
        self.assertNotEqual(code, 0)
        self.assertIn("01.txt, line 2:", out)
        self.write("translation", self.TRANSLATION + "\n  \n")
        self.assertEqual(run("pairs", self.folder, 1)[1], 0)
        self.write("marks", "1\t[灯り|Lamp]\n[続き|Lamp]\n")
        out, code = run("build", self.folder, 1)
        self.assertNotEqual(code, 0)
        self.assertIn("01.txt, line 2:", out)

    def test_whole(self):
        self.write("translation", self.TRANSLATION)
        out, code = run("pairs", self.folder, 1)
        self.assertEqual(code, 0)
        self.assertIn("6\tHowever, the lamp was lit again", out)
        self.write("marks", "1\t[ランプ|Lamp]\n2\t[ランプ|lamp]は[九時|nine]に[消えた|went & out]。\n6\t[ランプ|lamp]は[赤い|red]\n")
        out, code = run("build", self.folder, 1)
        self.assertIn("this is not the translation in the other file", out)
        self.assertIn("no marks yet", out)
        self.write("marks", "3\t[だれも|Nobody][また|again][灯そう|light]と[立ち上がらなかった|got]。\n4\t「[油|oil]の[せいかな|Is]」と[ヘイル氏|Mr. Hale]が[尋ねた|asked]。\n5\t「[それとも|Or][風|wind]か」\n"
                            "6\t[けれども|However][ランプ|lamp]は[また|again][灯され|lit]、[古い|old][ランプ|lamp#2]は[新しい|new][の|one][より|than][明るく|brighter][輝いた|shone]。\n", "a")
        out, code = run("build", self.folder, 1)
        self.assertRegex(out, r"Part 1: marks name \d+% of the words of the original")
        self.assertIn("1 marks checked", out)
        self.assertIn("Not checked: whether the translation is right", out)
        self.assertNotRegex(out, "(?i)good|finished|incomplete|want")
        page = self.page()
        self.assertIn("Page for Page reader software\nMIT License", page)
        self.assertIn('<p data-side="0" lang="en" dir="auto">The lamp went out at nine. <i>Nobody</i> got up to light it again.</p><p data-side="1" lang="ja" dir="auto">ランプは九時に消えた。<i>だれも</i>また灯そうと立ち上がらなかった。</p>', page)
        tied = json.loads(re.search(r'id="tied">(.*?)</script>', page).group(1))["tied"]
        src, dst, (s, t, links) = "The lamp went out at nine. Nobody got up to light it again.", "ランプは九時に消えた。だれもまた灯そうと立ち上がらなかった。", tied[1][0]
        self.assertIn((["went", "out"], ["消えた"]), [([src[a:z] for a, z in x], [dst[a:z] for a, z in y]) for x, y in links])
        self.assertNotIn("http", re.sub(r"http-equiv", "", page))                                     # the page asks nobody for anything

    MARKS = ("1\t[ランプ|Lamp]\n2\t[ランプ|lamp]は[九時|nine]に[消えた|went & out]。\n3\t[だれも|Nobody][また|again][灯そう|light]と[立ち上がらなかった|got]。\n"
             "4\t「[油|oil]の[せいかな|Is]」と[ヘイル氏|Mr. Hale]が[尋ねた|asked]。\n5\t「[それとも|Or][風|wind]か」\n"
             "6\t[けれども|However][ランプ|lamp]は[また|again][灯され|lit]、[古い|old][ランプ|lamp#2]は[新しい|new][の|one][より|than][明るく|brighter][輝いた|shone]。\n")

    def build(self, translation, marked):
        self.write("translation", translation)
        self.write("marks", marked)
        out, code = run("build", self.folder, 1)
        self.assertEqual(code, 0, out)
        return out

    @staticmethod
    def without(text, *numbers):
        return "".join(line for line in text.splitlines(True) if int(line.split("\t")[0]) not in numbers)

    def cover(self, out):
        return int(re.search(r"marks name (\d+)%", out).group(1))

    def test_missing_is_never_success(self):
        whole = self.cover(self.build(self.TRANSLATION, self.MARKS))
        out = self.build(self.without(self.TRANSLATION, 5), self.without(self.MARKS, 5))
        self.assertIn("Part 1 is incomplete: no translation yet for 5 ", out)
        self.assertIn("1 of 6 sentences are missing", out)
        self.assertIn("1 translated in part", out)
        self.assertNotIn("marks checked", out)
        self.assertLess(self.cover(out), whole)                                                       # leaving a sentence out does not raise the share
        self.assertNotIn("(translated)", run("open", os.path.join(self.dir, "lamp.md"), "--to", "ja", "--out", self.folder)[0])
        out = self.build(self.without(self.TRANSLATION, 5), self.without(self.MARKS, 5) + "5\t[ |wind]\n")                       # a mark around nothing is no translation
        self.assertIn("1 of 6 sentences are missing", out)

    def test_nothing_translated(self):
        self.write("translation", "\n")
        self.assertEqual(run("build", self.folder, 1)[1], 2)
        self.assertEqual(run("pairs", self.folder, 1)[1], 2)
        self.assertEqual(run("build", self.folder, 9)[1], 2)
        self.assertNotIn("translated)", run("open", os.path.join(self.dir, "lamp.md"), "--to", "ja", "--out", self.folder)[0])

    def test_broken_marks_are_named(self):
        for good, bad, said in (("[風|wind]", "[風|wind & storm]", "not in the original: storm"), ("[風|wind]", "[風|wind", "broken marks: a stray [, a stray |"),
                                ("[風|wind]か", "[風|wind][か|]", "broken marks: [か|]"), ("[風|wind]か", "[風|wind]か[|the]", "broken marks: [|the]")):
            for twice in ("", self.MARKS):                                                            # a second look does not excuse them
                out = self.build(self.TRANSLATION, twice + self.MARKS.replace(good, bad))
                self.assertIn(said, out)
                self.assertIn("1 want a second look", out)
                self.assertNotIn("marks checked", out)

    def test_unmarked_sentence_is_named(self):
        out = self.build(self.TRANSLATION, self.without(self.MARKS, 1))
        self.assertIn("(no marks yet)", out)
        self.assertIn("1 want a second look", out)

    def test_brackets_of_the_text_are_no_broken_marks(self):
        self.assertEqual(reader.malformed("[甲|A]は[1]に", "A in [1]", "甲は[1]に"), [])
        self.assertEqual(reader.malformed("[甲|A]は［注］[訳注]", "A", "甲は［注］[訳注]"), [])

    def test_left_as_it_is(self):
        out = self.build("".join("%d\t=\n" % n for n in range(1, 7)), "")
        self.assertIn("the same as the original: 1-6.", out)
        self.assertIn("6 sentences are the same as the original.", out)
        out = self.build(self.TRANSLATION.replace("「それとも風か」", "“Or is it the wind?”"), self.MARKS)
        self.assertIn("the same as the original: 5.", out)

    def test_note_where_the_page_does_not_run(self):
        """A preview without scripts, such as the Files app of an iPhone, keeps the note. A browser takes it away before anything is drawn."""
        page = bind.page(reader.load(self.folder), {}, self.folder)
        self.assertIn('<p id="still" lang="ja">', page)
        self.assertLess(page.index('id="still"'), page.index('getElementById("still").remove()'))
        self.assertLess(page.index('getElementById("still").remove()'), page.index("<main>"))
        self.assertEqual(set(bind.STILL), set(bind.WORDS))
        self.assertIn('lang="zh-tw"', bind.still("zh-TW"))
        self.assertIn('lang="pt"', bind.still("pt-BR"))
        self.assertIn('lang="en"', bind.still("sw"))

    def test_gaps_in_the_page(self):
        self.build(self.without(self.TRANSLATION, 2, 4, 5, 6), "3\t[だれも|Nobody][また|again][灯そう|light]と[立ち上がらなかった|got]。\n")
        page = self.page()
        self.assertIn('dir="auto">[まだ訳していません]<i>だれも</i>また', page)
        self.assertEqual(page.count('class="todo">まだ訳していません</p>'), 2)                             # every untranslated paragraph says so, not only the first
        s, t, links = json.loads(re.search(r'id="tied">(.*?)</script>', page).group(1))["tied"][1][0]
        src, dst = "The lamp went out at nine. Nobody got up to light it again.", "[まだ訳していません]だれもまた灯そうと立ち上がらなかった。"
        self.assertEqual((src[slice(*s)], dst[slice(*t)]), ("Nobody got up to light it again.", "だれもまた灯そうと立ち上がらなかった。"))
        self.assertIn(("Nobody", "だれも"), [(src[slice(*x[0])], dst[slice(*y[0])]) for x, y in links])

    def test_goes_on(self):
        self.write("translation", self.TRANSLATION)
        out, code = run("open", os.path.join(self.dir, "lamp.md"), "--to", "ja", "--out", self.folder)
        self.assertIn("(translated)", out)
        self.assertTrue(os.path.exists(os.path.join(self.folder, "translation", "01.txt")))

    def test_existing_workspace_preserved(self):
        path = os.path.join(self.dir, "lamp.md")
        dest = os.path.join(self.dir, "existing")
        os.makedirs(os.path.join(dest, "translation"))
        old = os.path.join(dest, "translation", "01.txt")
        reader.save(old, "1\tOlder work")
        out, code = run("open", path, "--to", "es", "--out", dest)
        self.assertEqual(code, 0, out)
        self.assertTrue(os.path.exists(os.path.join(dest + "-2", "book.json")))
        self.assertFalse(os.path.exists(os.path.join(dest, "book.json")))
        with open(old, encoding="utf-8") as f:
            self.assertEqual(f.read(), "1\tOlder work")

    def test_explicit_language_is_respected_on_resume(self):
        out, code = run("open", os.path.join(self.dir, "lamp.md"), "--to", "ja",
                        "--out", self.folder, "--from", "en-GB")
        self.assertEqual(code, 0, out)
        self.assertEqual(reader.load(self.folder + "-2")["from"], "en-gb")
        self.assertEqual(reader.load(self.folder)["from"], "en")

    def test_language_tag(self):
        self.assertEqual(reader.code("zh_Hant"), "zh-hant")
        self.assertEqual(reader.code("Brazilian Portuguese"), "pt-br")
        with self.assertRaises(sources.Refuse):
            reader.code("bad tag!")

    def test_same_language(self):
        self.assertEqual(run("open", os.path.join(self.dir, "lamp.md"), "--to", "en")[1], 2)

    def test_rare_characters(self):
        self.assertEqual([bind.units("a𠮷b")(p) for p in range(4)], [0, 1, 3, 4])


class Gaps(unittest.TestCase):
    """A paragraph of which only some sentences are translated."""

    def compose(self, done, to="en", src="Eins a. Zwei b. Drei c. Vier d."):
        b = {"src": src, "s": [list(s) for s in language.sentences(src)]}
        self.assertEqual(len(b["s"]), 4)
        text, em, tied = bind.compose({"to": to}, b, 0, {(0, k): (t, [[0, 1, "b"]], [[[[0, 4]], [[0, len(t) - 1]]]]) for k, t in done.items()})
        for (k, t), (s, d, links), (p, q, _) in zip(sorted(done.items()), tied, em):                  # all places still point at the same words
            self.assertEqual((s, text[slice(*d)], text[p:q]), (b["s"][k], t, t[0]))
            self.assertEqual((src[slice(*links[0][0][0])], text[slice(*links[0][1][0])]), (src[s[0]:s[0] + 4], t[:-1]))
        self.assertEqual(len(tied), len(done))
        return text

    def test_places(self):
        note = "[Not translated yet]"
        self.assertEqual(self.compose({2: "Three.", 3: "Four."}), note + " Three. Four.")
        self.assertEqual(self.compose({0: "One.", 3: "Four."}), "One. " + note + " Four.")
        self.assertEqual(self.compose({0: "One."}), "One. " + note)
        self.assertEqual(self.compose({1: "Two.", 3: "Four."}), note + " Two. " + note + " Four.")
        self.assertEqual(self.compose({0: "One.", 1: "Two.", 2: "Three.", 3: "Four."}), "One. Two. Three. Four.")
        self.assertIsNone(bind.compose({"to": "en"}, {"src": "Eins.", "s": [[0, 5]]}, 0, {})[0])

    def test_verse(self):
        self.assertEqual(self.compose({0: "One.", 3: "Four."}, src="Eins a.\nZwei b.\nDrei c.\nVier d."), "One.\n[Not translated yet]\n[Not translated yet]\nFour.")

    def test_languages(self):
        for to, start in {"ja": "[まだ訳していません]Two.", "zh": "[尚未翻译]Two.", "zh-tw": "[尚未翻譯]Two.", "ko": "[아직 번역하지 않았습니다] Two.", "de": "[Noch nicht übersetzt] Two.",
                          "fi": "[Not translated yet] Two.", "ar": "\u200f[Not translated yet] Two."}.items():
            self.assertTrue(self.compose({1: "Two."}, to).startswith(start), to)


@unittest.skipUnless(pdf, "pypdfium2 and Pillow are not installed")
class Pdf(unittest.TestCase):
    @staticmethod
    def make(path, *pages, width=400, height=500):
        """The smallest PDF that has text in it. pages: lists of (x, y from the top, size, bold, text)"""
        parts = ["<</Type/Catalog/Pages 2 0 R>>", "<</Type/Pages/Kids[%s]/Count %d>>" % (" ".join("%d 0 R" % (5 + 2 * n) for n in range(len(pages))), len(pages)),
                 "<</Type/Font/Subtype/Type1/BaseFont/Times-Roman>>", "<</Type/Font/Subtype/Type1/BaseFont/Times-Bold>>"]
        for lines in pages:
            text = "".join("BT /F%d %g Tf %g %g Td (%s) Tj ET\n" % (2 if b else 1, s, x, height - y, t.replace("(", "\\(").replace(")", "\\)")) for x, y, s, b, t in lines)
            parts += ["<</Type/Page/Parent 2 0 R/MediaBox[0 0 %d %d]/Contents %d 0 R/Resources<</Font<</F1 3 0 R/F2 4 0 R>>>>>>" % (width, height, len(parts) + 2),
                      "<</Length %d>>stream\n%sendstream\n" % (len(text.encode("latin-1")), text)]
        with open(path, "wb") as f:
            f.write(b"%PDF-1.4\n")
            places = []
            for n, part in enumerate(parts, 1):
                places.append(f.tell())
                f.write(f"{n} 0 obj{part}endobj\n".encode("latin-1"))
            xref = f.tell()
            size = len(parts) + 1
            f.write(f"xref\n0 {size}\n0000000000 65535 f \n".encode("ascii"))
            for place in places:
                f.write(f"{place:010d} 00000 n \n".encode("ascii"))
            f.write(f"trailer<</Size {size}/Root 1 0 R>>\nstartxref\n{xref}\n%%EOF\n".encode("ascii"))

    def test_paragraphs(self):
        folder = tempfile.mkdtemp()
        body = ["The lamp went out at nine, and nobody got up to", "light it again. The wind had been at the win-", "dow all evening, and the lamp had shone less", "and less. In the end it was dark."]
        lines = [(147, 60, 18, True, "The Old Lamp")] + [(50, 100 + 14 * i, 11, False, t) for i, t in enumerate(body)] + [(50, 180, 11, True, "1 Morning")] + [(50, 200 + 14 * i, 11, False, t) for i, t in enumerate(body)] + [(200, 480, 9, False, "7")]
        self.make(os.path.join(folder, "a.pdf"), lines)
        b = pdf.read(os.path.join(folder, "a.pdf"), folder)
        self.assertEqual([(x["k"], x["src"][:14]) for x in b["blocks"]], [("h1", "The Old Lamp"), ("p", "The lamp went "), ("h2", "1 Morning"), ("p", "The lamp went ")])
        self.assertIn("at the window all evening", b["blocks"][1]["src"])
        self.assertTrue(b["blocks"][0]["center"])
        self.assertTrue(os.path.exists(os.path.join(folder, b["pages"][0]["img"])))
        word = next(m for m in b["blocks"][1]["map"] if b["blocks"][1]["src"][m[3]:m[4]] == "lamp")
        self.assertAlmostEqual(word[1], 50 + 11 * (0.611 + 0.5 + 0.444 + 0.25), delta=1)                # Times: T h e and a space

    BODY = [(50, 100 + 14 * i, 11, False, t) for i, t in enumerate(["The lamp went out at nine, and nobody got up to", "light it again. The wind had been at the door", "all evening, and it was dark."])]

    def kinds(self, *tops):
        """What becomes of the lines at the top of each page."""
        folder = tempfile.mkdtemp()
        self.make(os.path.join(folder, "a.pdf"), *[[*top, *self.BODY, (200, 480, 9, False, str(n + 7))] for n, top in enumerate(tops)])
        b = pdf.read(os.path.join(folder, "a.pdf"), folder)
        self.assertNotIn("7", [x["src"] for x in b["blocks"]])
        self.assertTrue(any(x["k"] == "p" and x["src"].startswith("The lamp") for x in b["blocks"]))
        flow = [i for i in b["flow"] if isinstance(i, int)]
        return [(x["src"], x["k"], i in flow) for i, x in enumerate(b["blocks"]) if x["k"] != "p"]

    def test_title_at_the_top(self):
        for y in (24, 36, 60):
            self.assertEqual(self.kinds([(147, y, 18, True, "The Old Lamp")]), [("The Old Lamp", "h1", True)], y)
        self.assertEqual(self.kinds([(147, 24, 18, False, "The Old Lamp")], [(170, 24, 9, False, "The Old Lamp")]),
                         [("The Old Lamp", "h1", True), ("The Old Lamp", "skip", False)])               # the title comes back as a small running head

    def test_running_heads_stay_out(self):
        self.assertEqual(self.kinds([(147, 24, 9, False, "The Old Lamp")]), [("The Old Lamp", "skip", False)])
        self.assertEqual(self.kinds([(147, 24, 11, True, "The Old Lamp")]), [("The Old Lamp", "skip", False)])
        heads = ["Lamp to Lantern", "Lantern to Light", "Light to Lustre"]                          # large ones too, when the next pages have them
        self.assertEqual(self.kinds(*[[(50, 24, 16, True, t)] for t in heads]), [(t, "skip", False) for t in heads])
        self.assertEqual(self.kinds([(50, 24, 16, True, heads[0])], [], [(50, 24, 16, True, heads[2])]), [(heads[0], "skip", False), (heads[2], "skip", False)])
        self.assertEqual(self.kinds([(200, 24, 18, False, "12")]), [])


class SamplePdf(unittest.TestCase):
    """Check the sample and the fixture writer even without a PDF reader."""

    def test_after_dark(self):
        story = Path(__file__).resolve().parents[1] / "examples" / "after-dark.md"
        title, *body = story.read_text(encoding="utf-8").strip().split("\n\n")
        lines = [(144, 42, 23, True, title.removeprefix("# "))]
        lines += [(57, 98 + 45 * i, 15, False, text) for i, text in enumerate(body)]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "after-dark.pdf"
            Pdf.make(path, lines, height=285)
            data = path.read_bytes()
        self.assertEqual(data, story.with_suffix(".pdf").read_bytes())
        self.assertIn(b"\nendstream\nendobj\n", data)
        self.assertRegex(data, rb">>\nstartxref\n\d+\n%%EOF\n\Z")
        offset = int(data.splitlines()[-2])
        table = data[offset:].splitlines()
        self.assertEqual(table[0], b"xref")
        count = int(table[1].split()[1])
        for n in range(1, count):
            place = int(table[n + 2][:10])
            self.assertTrue(data.startswith(f"{n} 0 obj".encode("ascii"), place))


if __name__ == "__main__":
    unittest.main()
