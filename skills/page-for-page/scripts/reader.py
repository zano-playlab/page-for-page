#!/usr/bin/env python3
"""Page for Page: a book in its own language on the left, its translation on the right, tied word by word.

    reader.py open  <file or web address> --to ja     cuts a book into parts and makes a folder for it
    reader.py show  <folder> <part>                   the sentences of a part, numbered, ready to be translated
    reader.py pairs <folder> <part>                   the sentences with their translation, ready to be marked
    reader.py build <folder> [part]                   checks what was written and makes the page to read
    reader.py lend  <folder or page.html>             lends the page to a tablet in the same Wi-Fi for a few hours

The translating is done by whoever runs this, usually an AI. These commands cut, check and bind; they never call a model.
"""
import argparse
import difflib
import hashlib
import json
import os
import re
import sys
import tempfile
import types
import urllib.request

sys.dont_write_bytecode = True                      # leaves nothing behind in the folder of the skill
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bind
import language
import marks
import sources

NAMES = dict(zip("en ja zh ko de fr es it pt nl sv da no fi pl cs sk hu ro hr tr el ru uk bg ar fa he ur hi bn ta th vi id ms ca".split(),
                 "English Japanese Chinese Korean German French Spanish Italian Portuguese Dutch Swedish Danish Norwegian Finnish Polish Czech Slovak Hungarian Romanian Croatian Turkish "
                 "Greek Russian Ukrainian Bulgarian Arabic Persian Hebrew Urdu Hindi Bengali Tamil Thai Vietnamese Indonesian Malay Catalan".split()))
PART = 4000                                        # characters in a part: what can be translated with care in one go
REAL = re.compile(r"[^\W\d_]")
HEADING = {"h1", "h2", "h3"}


VARIANTS = {"zh-tw": "Traditional Chinese", "zh-hk": "Traditional Chinese", "zh-hant": "Traditional Chinese", "zh-cn": "Simplified Chinese", "zh-hans": "Simplified Chinese",
            "pt-br": "Brazilian Portuguese", "en-gb": "British English", "en-us": "American English"}


def name(code):
    return VARIANTS.get(code.lower()) or NAMES.get(language.base(code), code)


def code(text):
    """--to Japanese means --to ja."""
    low = text.strip().lower().replace("_", "-")
    value = next((c for c, n in [*NAMES.items(), *VARIANTS.items()] if n.lower() == low), low)
    if not re.fullmatch(r"[a-z]{2,8}(?:-[a-z0-9]{1,8})*", value):
        raise sources.Refuse("Use a language name or a language tag such as ja, pt-BR or zh-Hant.")
    return value


# ---------- the folder ----------

def load(folder):
    try:
        with open(os.path.join(folder, "book.json"), encoding="utf-8") as f:
            return json.load(f)
    except OSError:
        raise sources.Refuse("There is no book in %s. Start with: reader.py open <file> --to <language>" % folder)


def save(path, text):
    """Written beside the old file and then moved over it: a reader never sees half a file."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=os.path.dirname(path) or ".", prefix=".", suffix=".part")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(temp, 0o644)
    os.replace(temp, path)


def path_of(book, folder, kind, n):
    return os.path.join(folder, kind, "%0*d.txt" % (max(2, len(str(len(book["parts"])))), n))


LINE = re.compile(r"^\s*(\d+)[.)]?(?:\s*[\t|:：]\s*|\s+)(.*\S)\s*$")


def written(path, times=None):
    """number -> line. A number that comes twice was corrected: the last one counts. times: how often each was written"""
    out = {}
    try:
        with open(path, encoding="utf-8-sig") as f:
            for pos, line in enumerate(f, 1):
                m = LINE.match(line)
                if m:
                    out[int(m.group(1))] = m.group(2)
                    if times is not None:
                        times[int(m.group(1))] = times.get(int(m.group(1)), 0) + 1
                elif line.strip():
                    raise sources.Refuse("%s, line %d: expected a sentence number, a tab and the text on one line. "
                                         "Join wrapped lines and try again." % (path, pos))
    except OSError:
        return None
    return out


def part_of(book, n):
    if not 1 <= n <= len(book["parts"]):
        raise sources.Refuse("There are %d parts." % len(book["parts"]))
    part = book["parts"][n - 1]
    return part, {k + 1: tuple(place) for k, place in enumerate(book["order"][part["from"]:part["to"]])}


def terms(folder):
    try:
        with open(os.path.join(folder, "terms.txt"), encoding="utf-8") as f:
            return [line.rstrip() for line in f if line.strip()]
    except OSError:
        return []


# ---------- open ----------

def fetch(url):
    m = re.match(r"https?://arxiv\.org/abs/(\S+)", url)
    if m:
        url = "https://arxiv.org/pdf/" + m.group(1)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; page-for-page)"})
    try:
        with urllib.request.urlopen(request, timeout=60) as r:
            data, kind = r.read(), r.headers.get_content_type()
    except Exception as e:
        raise sources.Refuse("The page could not be fetched (%s). Save it as a file and open that." % e)
    tail = re.sub(r"[?#].*", "", url).rstrip("/").rsplit("/", 1)[-1]
    if not os.path.splitext(tail)[1]:
        tail += {"application/pdf": ".pdf", "application/epub+zip": ".epub", "text/plain": ".txt"}.get(kind, ".html")
    path = os.path.join(tempfile.mkdtemp(prefix="page-for-page-"), re.sub(r"[^\w.-]+", "-", tail)[-80:])
    with open(path, "wb") as f:
        f.write(data)
    return path


def weight(text):
    """Japanese and Chinese say more in fewer characters."""
    return len(text) + 1.5 * len(re.findall("[" + language.CJK + "]", text))


def divide(blocks, order):
    """Chapters are cut into parts of about the same length; short ones share a part. A long paragraph may be cut between two sentences."""
    size = [weight(blocks[i]["src"][slice(*blocks[i]["s"][k])]) for i, k in order]
    chapters, before = [], None                    # [first sentence, one past the last]
    for at, (i, k) in enumerate(order):
        b = blocks[i]
        begins = not k and (b.get("top") or b["k"] in ("h1", "h2")) and before not in ("h1", "h2")
        if not chapters or begins and sum(size[chapters[-1][0]:at]) > PART * 0.6:
            chapters.append([at, at])
        chapters[-1][1] = at + 1
        before = b["k"]
    parts = []
    for a, z in chapters:
        heads, now = {}, None                      # a chapter is called after the headings that most of its text stands under
        for at in range(a, z):
            i = order[at][0]
            if blocks[i]["k"] in ("h1", "h2") or blocks[i]["k"] == "h3" and now is None:
                now = i
            heads[now] = heads.get(now, 0) + size[at]
        total, so_far, cuts = sum(size[a:z]), 0, [a]
        title = " / ".join(re.sub(r"\s+", " ", blocks[i]["src"]) for i, n in heads.items() if i is not None and n > total * 0.2)
        pieces = max(1, round(total / PART))
        for at in range(a, z - 1):
            so_far += size[at]
            over = so_far - total * len(cuts) / pieces
            if len(cuts) < pieces and over >= 0 and (order[at + 1][1] == 0 or over > PART * 0.2):         # between two paragraphs, if one ends soon
                cuts.append(at + 1)
        cuts.append(z)
        parts += [{"title": title, "of": [n + 1, len(cuts) - 1], "from": p, "to": q} for n, (p, q) in enumerate(zip(cuts, cuts[1:]))]
    return parts


def open_book(args):
    path = fetch(args.source) if re.match(r"https?://", args.source) else os.path.expanduser(args.source)
    if not os.path.isfile(path):
        raise sources.Refuse("There is no file %s" % path)
    with open(path, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()[:16]
    stem = re.sub(r"[^\w.-]+", "-", os.path.splitext(os.path.basename(path))[0]).strip("-.")[:48] or "book"
    to = code(args.to)
    specified = code(args.lang) if args.lang else None
    requested = os.path.normpath(args.out) if args.out else "%s-%s" % (stem, to)
    for n in range(1, 1000):
        folder = requested if n == 1 else "%s-%d" % (requested, n)
        if not os.path.lexists(folder):
            break
        if not os.path.isdir(folder) or os.path.islink(folder):
            continue
        if not os.listdir(folder):
            break
        # An unrelated folder may already contain numbered translation files.
        try:
            old = load(folder)
        except (sources.Refuse, ValueError):
            continue
        if (isinstance(old, dict) and old.get("digest") == digest and old.get("to") == to
                and (not specified or old.get("from") == specified)):
            return outline(old, folder)
    else:
        raise sources.Refuse("Choose a new, empty output folder with --out.")

    raw = sources.read(path)
    if raw is None:
        import pdf
        raw = pdf.read(path, folder)
    blocks = [b for b in raw["blocks"] if b.get("src") or b["k"] in ("img", "hr")]
    for b in blocks[:20]:                          # "by O. Henry" is no chapter
        if raw["author"] and b["k"] in HEADING and re.fullmatch(r"(?:by|von|par|de|di|door|av)?\s*" + re.escape(raw["author"]) + r"\W*", b["src"], re.I):
            b["k"] = "p"
    text = "\n".join(b.get("src", "") for b in blocks)
    if not REAL.search(text):
        raise sources.Refuse("No text was found in this file.")
    lang = specified or language.detect(text)
    if language.base(lang) == language.base(to) and not args.lang:
        raise sources.Refuse("This text is already in %s. If that is wrong, say which language it is in with --from." % name(lang))
    blocks = [b for b in blocks if b["k"] != "img" or b["img"] in raw["files"]]                  # the pictures of a web page are not in the file
    order = []
    for i, b in enumerate(blocks):
        if b["k"] == "img":
            b["img"] = picture(folder, b["img"], raw["files"][b["img"]])
        elif "src" in b:
            mark = b["k"] in ("p", "li") and language.MARK.match(b["src"])                      # the number of a list item stays as it is, and so do formulas and lists of references
            b["s"] = [[a, z] for a, z in language.sentences(b["src"], mark.end() if mark else 0) if REAL.search(b["src"][a:z])] if b["k"] not in ("skip", "ref") else []
            order += [[i, k] for k in range(len(b["s"]))]
    if not order:
        raise sources.Refuse("No translatable sentences were found. Check the source text or use a text file.")
    book = {"title": raw["title"] or stem, "author": raw["author"], "from": lang, "to": to, "digest": digest, "parts": divide(blocks, order), "order": order, "blocks": blocks}
    book.update({k: v for k, v in raw.items() if k not in ("title", "author", "blocks", "files")})
    save(os.path.join(folder, "book.json"), json.dumps(book, ensure_ascii=False, separators=(",", ":")))
    for kind in ("translation", "marks"):
        os.makedirs(os.path.join(folder, kind), exist_ok=True)
    return outline(book, folder)


def picture(folder, name, data):
    path = os.path.join("pictures", re.sub(r"[^\w.-]+", "-", name)[-60:])
    os.makedirs(os.path.join(folder, "pictures"), exist_ok=True)
    with open(os.path.join(folder, path), "wb") as f:
        f.write(data)
    return path


def outline(book, folder):
    """The parts, one line for each chapter, and what is done already."""
    parts, chars = book["parts"], [book["blocks"][i]["s"][k][1] - book["blocks"][i]["s"][k][0] for i, k in book["order"]]
    found = [translation(book, folder, n + 1, part_of(book, n + 1)[1]) for n in range(len(parts))]
    done, begun = [said is not None and not missing for said, missing in found], [said is not None and bool(missing) for said, missing in found]
    print(book["title"] + (", " + book["author"] if book["author"] else ""))
    print("{} -> {}, {:,} characters, {:,} sentences, {} parts".format(name(book["from"]), name(book["to"]), sum(chars), len(chars), len(parts)))
    print("folder: " + folder + "\n")
    n = 0
    while n < len(parts):
        end = n + parts[n]["of"][1]
        some = "%d of %d translated" % (sum(done[n:end]), end - n) if any(done[n:end]) else ""
        gaps = "%d with sentences missing" % sum(begun[n:end]) if any(begun[n:end]) else ""
        state = "   (translated)" if all(done[n:end]) else "   (%s)" % ", ".join(filter(None, (some, gaps))) if some or gaps else ""
        print("  {:<9} {:>7,}  {}{}".format("part %d" % end if end == n + 1 else "%d-%d" % (n + 1, end), sum(chars[parts[n]["from"]:parts[end - 1]["to"]]), parts[n]["title"][:70], state))
        n = end
    print("\nnext: reader.py " + ("show %s %d" % (folder, done.index(False) + 1) if False in done else "build " + folder))


# ---------- show and pairs ----------

def sentence(book, place, stars=True):
    """One sentence of the original. Bold and italic words carry stars, as in Markdown."""
    b = book["blocks"][place[0]]
    a, z = b["s"][place[1]]
    text = b["src"][a:z]
    if stars:
        em = [(max(p, a) - a, min(q, z) - a, "**" if t == "b" else "*") for p, q, t in b.get("em") or [] if t in "bi" and p < z and q > a]
        for p, q, star in sorted(em, reverse=True):
            if text[p:q].strip() and (p, q) != (0, len(text)):
                text = text[:p] + star + text[p:q] + star + text[q:]
    return re.sub(r"\s+", " ", text)


LABEL = {"h1": "title", "h2": "heading", "h3": "heading", "quote": "quotation", "cap": "caption", "fn": "footnote", "pre": "set as typed", "li": "list"}


def lines(book, places, row):
    before = None
    for n, (i, k) in places.items():
        if i != before:
            kind = LABEL.get(book["blocks"][i]["k"], "")
            print(("" if before is None else "\n") + ("(%s)" % kind if kind else ""), end="\n" if kind else "")
            before = i
        print(row(n, (i, k)))


def punctuation(lang):
    signs = "「」（）！？" if language.base(lang) == "ja" or name(lang) == "Traditional Chinese" else "“”（）！？" if language.base(lang) == "zh" else ""
    return "%s punctuation in full width, %s" % (name(lang), signs) if signs else "the punctuation of books in %s" % name(lang)


def show(args):
    book = load(args.folder)
    part, places = part_of(book, args.part)
    file, stars = path_of(book, args.folder, "translation", args.part), any("*" in sentence(book, p) for p in places.values())
    print("%s, part %d of %d%s: %d sentences." % (book["title"], args.part, len(book["parts"]), " (%s)" % part["title"] if part["title"] else "", len(places)))
    print("Translate them from %s into %s. Write to %s one line per sentence: the number, a tab, the translation. Nothing else in the file.\n" % (name(book["from"]), name(book["to"]), file))
    print("- It should read like a good published translation, in the voice of the book, with %s." % punctuation(book["to"]))
    print("- The lines of a paragraph are set one after the other, so a sentence may run on into the next line where that reads better.")
    print("- = alone leaves a line as it is (formulas, code, addresses)." + (" *Stars* are italics or bold: put them around the same words in the translation." if stars else ""))
    print("Then: reader.py pairs %s %d" % (args.folder, args.part))
    known = terms(args.folder)
    if known:
        print("\nWords already settled (terms.txt):\n  " + "\n  ".join(known[-80:]))
    if args.part > 1:
        _, earlier = part_of(book, args.part - 1)
        said, tail = written(path_of(book, args.folder, "translation", args.part - 1)) or {}, list(earlier.items())[-3:]
        print("\nJust before (already done, not to be written again):")
        for n, place in tail:
            print("  " + sentence(book, place) + ("\n  -> " + said[n] if n in said else ""))
    print("\n----\n")
    lines(book, places, lambda n, place: "%d\t%s" % (n, sentence(book, place)))
    print("\n---- end of part %d, %d lines to write" % (args.part, len(places)))


def split_stars(text, wanted):
    """*word* -> word, and where it stood. Only where the original has such words, so that a real star stays a star."""
    if not wanted:
        return text, []
    out, em, at = "", [], 0
    for m in re.finditer(r"(\*\*|\*)(?=\S)(.+?)(?<=\S)\1", text):
        out += text[at:m.start()]
        em.append([len(out), len(out) + len(m.group(2)), "b" if len(m.group(1)) > 1 else "i"])
        out += m.group(2)
        at = m.end()
    return out + text[at:], em


def translation(book, folder, n, places):
    """number -> (translation, emphasis) or None for a line that stays as it is, all None if there is nothing yet; and what is missing."""
    said, marked = written(path_of(book, folder, "translation", n)), written(path_of(book, folder, "marks", n))
    said = {**{k: marks.strip(v) for k, v in (marked or {}).items()}, **(said or {})}
    out, missing = {}, []
    for k, place in places.items():
        if not said.get(k, "").strip():
            missing.append(k)
        elif said[k] == "=":
            out[k] = None
        else:
            out[k] = split_stars(said[k], any(t in "bi" for _, _, t in book["blocks"][place[0]].get("em") or []))
    return out or None, missing                    # a file without a single line for this part is no translation


def runs(numbers):
    """1 2 3 7 -> 1-3, 7"""
    out = []
    for n in numbers:
        if out and out[-1][1] == n - 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(str(a) if a == z else "%d-%d" % (a, z) for a, z in out)


MARKING = """%s, part %d: %d sentences and their translation.
Tie the words together: when the reader picks a word on one side, its counterpart lights up on the other. A word without a mark has no answer, only its neighbour glows faintly.
Write to %s one line per sentence: the number, a tab, and the translation again, unchanged, with every word that has a counterpart marked as [translation|original]. For example

  12  The old man put his hat on, and the old dog got up too.
      老人が帽子をかぶると、老犬も起き上がった。
  ->
  12  [老|old][人|man]が[帽子|hat]を[かぶる|put & on][と|and]、[老|old#2][犬|dog][も|too][起き上がった|got up]。

- Every word of the original that means something appears in a mark, small ones too: [もし|If], [とても|very], [だけ|only], [けれども|but]. Only articles, helper verbs, particles and punctuation that answer to nothing are left out.
- Where the translation says it in another way, a word belongs to the piece that carries its meaning: "Give it to me" is [ください|Give & me].
- Mark the smallest pieces that correspond on their own: [老|old][犬|dog], never [老犬|old dog], unless the two cannot be taken apart.
- Copy the words of the original exactly as they stand there. Words that stand apart are joined with " & ".
- When a word stands in the sentence more than once, say which one is meant: old#2 is the second "old".
Write it straight down, there is no need to work it out beforehand: the next command checks every line and names what is missing.
Then: reader.py build %s %d

----
"""


def pairs(args):
    book = load(args.folder)
    _, places = part_of(book, args.part)
    said, missing = translation(book, args.folder, args.part, places)
    file = path_of(book, args.folder, "translation", args.part)
    if said is None:
        raise sources.Refuse("Part %d is not translated yet: there is no translation in %s." % (args.part, file))
    todo = {n: p for n, p in places.items() if said.get(n)}
    if missing:
        print("%d sentences have no translation yet: %s. Add their lines to %s first." % (len(missing), runs(missing), file))
        for n in missing[:12]:
            print("%d\t%s" % (n, sentence(book, places[n])))
        print()
    print(MARKING % (book["title"], args.part, len(todo), path_of(book, args.folder, "marks", args.part), args.folder, args.part))
    lines(book, todo, lambda n, place: "%d\t%s\n\t%s" % (n, sentence(book, place, False), said[n][0]))
    print("\n---- end of part %d, %d lines to mark" % (args.part, len(todo)))


# ---------- build ----------

def carry(text, links, wanted):
    """The marked line should repeat the translation. Where it differs a little, the places move along. -> links, how alike the two are"""
    if text == wanted:
        return links, 1.0
    match = difflib.SequenceMatcher(None, text, wanted, autojunk=False)
    to = {a + k: b + k for a, b, size in match.get_matching_blocks() for k in range(size)}
    out = []
    for there, here in links:
        moved = [[min(p), max(p) + 1] for p in ([to[i] for i in range(a, z) if i in to] for a, z in here) if p]
        if moved:
            out.append([there, moved])
    return out, match.ratio()


def same_words(text):
    """A line that is left as it is: every word answers to itself."""
    return [[[list(m.span())], [list(m.span())]] for m in language.WORD.finditer(text)]


GOOD = 0.93                                        # the share of words that marks should name before a part is left alone


def malformed(line, *texts):
    """Marks that lack a side or a bracket. texts: the original and its translation, which may hold brackets of their own."""
    out = [m.group() for m in marks.MARK.finditer(line) if not m.group(1).strip() or not m.group(2).strip(" &")]
    rest = marks.strip(line)
    return out + ["a stray " + c for c in "[]|" if rest.count(c) > max(t.count(c) for t in texts)]


def check(book, folder, n, places):
    """What can be told without understanding the text. -> None if nothing is translated, otherwise

    done     what can be bound
    missing  sentences without a translation
    kept     sentences that stand in the translation as they are in the original
    marked   is there anything to go by, or are the marks still to be written?
    cover    the share of words of the whole part, missing sentences included, that a mark names
    thin     do the marks of the translated sentences name too few words?
    wrong    lines to look at again: (number, original, marked line, complaints, is it wrong or only incomplete)
    dark     the words of the translated sentences that no mark names
    """
    said, missing = translation(book, folder, n, places)
    if said is None:
        return None
    alone = written(path_of(book, folder, "translation", n)) or {}
    times = {}
    marked = written(path_of(book, folder, "marks", n), times) or {}
    done, kept, wrong, words, absent, dark = {}, [], [], 0, 0, []
    for k, place in places.items():
        src = sentence(book, place, False)
        raw = book["blocks"][place[0]]["src"][slice(*book["blocks"][place[0]]["s"][place[1]])]
        if k not in said:
            absent += marks.unmarked(raw, [], book["from"])[0]
            continue
        if said[k] is None:
            kept.append(k)
            done[place] = (raw, [], same_words(raw))
            continue
        dst, em = said[k]
        if dst == src:
            kept.append(k)
        links = []
        if k in marked and marked[k] != "=":
            text, links, lost = marks.read(split_stars(marked[k], bool(em))[0], raw)
            links, alike = carry(text, links, dst)
            total, unmarked = marks.unmarked(raw, links, book["from"])
            bad, wide, note = malformed(marked[k], raw, alone.get(k, "")), marks.too_wide(links, raw), []
            if alike < 0.8:
                note.append("this is not the translation in the other file: " + dst)
            elif lost:
                note.append("not in the original: " + ", ".join(lost))
            if bad:
                note.append("broken marks: " + ", ".join(bad))
            wrongly = bool(note)
            if alike >= 0.8 and times[k] < 2:      # after a second look, what is left has no counterpart
                note += ["unmarked: " + ", ".join(unmarked)] if unmarked else []
                note += ["marked in one piece, split it: " + "; ".join(wide)] if wide else []
            if note:
                wrong.append((k, src, marked[k], note, wrongly))
        else:
            total, unmarked = marks.unmarked(raw, [], book["from"])
            wrong.append((k, src, dst, ["no marks yet"], total > 0))
        words += total
        dark += unmarked
        done[place] = (dst, em, links)
    return types.SimpleNamespace(done=done, missing=missing, kept=kept, marked=bool(marked) or not wrong, wrong=wrong, dark=dark,
                                 cover=1 - (len(dark) + absent) / (words + absent) if words + absent else 1.0, thin=len(dark) > words * (1 - GOOD) and bool(wrong))


CHECKED = "marks checked"                        # says nothing about the meaning


def state_of(found):
    if found is None:
        return "to be translated"
    if found.missing:
        return "translated in part"
    if not found.marked:
        return "want marks"
    return "want a second look" if found.thin or any(w[4] for w in found.wrong) else CHECKED


def report(book, folder, n, found):
    """What was found in one part, and what to write next."""
    if found.missing:
        print("Part %d is incomplete: no translation yet for %s (%s)." % (n, runs(found.missing), path_of(book, folder, "translation", n)))
    if found.kept:
        print("Part %d: the same as the original: %s. Right for names, formulas and code; anything else still has to be translated." % (n, runs(found.kept)))
    if not found.marked:
        print("Part %d: the words are not tied yet: reader.py pairs %s %d" % (n, folder, n))
        return
    print("Part %d: marks name %d%% of the words of the original%s (small words such as articles are not counted)." % (n, found.cover * 100, ", missing sentences included" if found.missing else ""))
    wrong = found.wrong if found.thin else [w for w in found.wrong if w[4]]
    if found.thin:
        print("They should name %d%% or more of the words in the translated sentences. Most of the words named below do have a counterpart in the translation, "
              "or belong to an expression that has one: mark it." % (GOOD * 100))
    elif found.dark:
        print("Without a mark: %s%s." % (", ".join(dict.fromkeys(found.dark[:20])), ", ..." if len(found.dark) > 20 else ""))
    if wrong:
        print("%s, complete, at the end of %s (the last line with a number counts), then build again. Only a word that truly answers to nothing stays without a mark.\n"
              % ("Write these %d lines again" % len(wrong) if len(wrong) > 1 else "Write this line again", path_of(book, folder, "marks", n)))
        for k, src, line, notes, _ in wrong:
            print("%d\t%s\n\t%s\n\t(%s)" % (k, src, line, "; ".join(notes)))
        print()


def build(args):
    book = load(args.folder)
    total, done, state, kept = len(book["parts"]), {}, {kind: [] for kind in (CHECKED, "want marks", "want a second look", "translated in part", "to be translated")}, 0
    if args.part is not None:
        part_of(book, args.part)                   # is there such a part?
    for n in range(1, total + 1):
        found = check(book, args.folder, n, part_of(book, n)[1])
        state[state_of(found)].append(n)
        if found is None:
            if args.part == n:
                print("Part %d is not translated yet: reader.py show %s %d" % (n, args.folder, n))
            continue
        done.update(found.done)
        kept += len(found.kept)
        if args.part == n:
            report(book, args.folder, n, found)
    if not done:
        raise sources.Refuse("Nothing is translated yet. Start with: reader.py show %s 1" % args.folder)
    file = os.path.join(args.folder, os.path.basename(os.path.abspath(args.folder)) + ".html")
    save(file, bind.page(book, done, args.folder))
    print("Page: %s (%.1f MB)" % (os.path.abspath(file), os.path.getsize(file) / 1e6))
    print("Parts, %d in all: %s" % (total, "; ".join("%s %s" % (runs(ns), kind) for kind, ns in state.items() if ns)))
    absent = len(book["order"]) - len(done)
    if absent:
        print("The translation is incomplete: %d of %d sentences are missing." % (absent, len(book["order"])))
    if kept:
        print("%d sentences are the same as the original." % kept if kept > 1 else "1 sentence is the same as the original.")
    print("Not checked: whether the translation is right, and whether the marks tie words of the same meaning.")


def lend(args):
    import lending                                 # only here: the other commands never open a port
    if args.stop:
        return lending.stop(args.stop)
    if not args.page:
        raise sources.Refuse("Which page? reader.py lend <folder or page.html>")
    lending.lend(args.page, args.hours, args.address, not args.no_window)


def main():
    parser = argparse.ArgumentParser(prog="reader.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("open")
    p.add_argument("source")
    p.add_argument("--to", required=True, help="the language to read in, such as ja")
    p.add_argument("--from", dest="lang", help="the language of the book, if it is not recognised")
    p.add_argument("--out", help="the folder to make")
    p.set_defaults(run=open_book)
    for command, run in (("show", show), ("pairs", pairs)):
        p = sub.add_parser(command)
        p.add_argument("folder")
        p.add_argument("part", type=int)
        p.set_defaults(run=run)
    p = sub.add_parser("build")
    p.add_argument("folder")
    p.add_argument("part", type=int, nargs="?")
    p.set_defaults(run=build)
    p = sub.add_parser("lend")
    p.add_argument("page", nargs="?", help="the folder of the book, or the finished page")
    p.add_argument("--hours", type=float, default=3, help="how long the address works, 3 if not given")
    p.add_argument("--address", help="another address of this computer, if the first one cannot be reached")
    p.add_argument("--no-window", action="store_true", help="only print the address, do not show the QR code")
    p.add_argument("--stop", metavar="ADDRESS", help="end it before the time is up")
    p.set_defaults(run=lend)
    args = parser.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        sys.exit(args.run(args) or 0)
    except sources.Refuse as e:
        print(e, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
