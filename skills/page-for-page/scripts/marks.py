"""The marks that tie a translation to its original, word by word.

    [老人|old man]が[帽子|hat]を…、[老|old#2][犬|dog]も…      a piece of the translation | the words of the original it stands for
    [かぶる|put & on]                                         words that stand apart

Written by quoting, not by number: a quotation can be checked against the sentence, a miscounted number cannot.
"""
import re

import language

MARK = re.compile(r"\[([^\[\]|]*)\|([^\[\]]*)\]")
_SAME = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "–": "—", "―": "—", "‑": "-", "‐": "-", "\u00a0": " ", "\n": " "})


def plain(text):
    """Quotation marks and dashes are typed in many ways; none of them should make a word unfindable."""
    return "".join(c.lower() if len(c.lower()) == 1 else c for c in text.translate(_SAME))          # every character keeps its place


def _is_word(ch):
    return ch.isalnum() and not re.match("[" + language.CJK + "\u0e00-\u0e7f]", ch)


def find(hay, needle):
    """All places of a word or phrase: whole words where words are set apart by spaces, any place where they are not."""
    out, at = [], hay.find(needle)
    while needle and at >= 0:
        end = at + len(needle)
        cut_front = at > 0 and _is_word(needle[0]) and _is_word(hay[at - 1])
        cut_back = end < len(hay) and _is_word(needle[-1]) and _is_word(hay[end])
        if not cut_front and not cut_back:
            out.append((at, end))
        at = hay.find(needle, at + 1)
    # "game" is the free-standing one before it is the one in "game's" or "game-like"
    whole = [(a, z) for a, z in out if not re.search(r"\w['-]$", hay[:a]) and not re.match(r"['-]\w", hay[z:])]
    return whole or out


def clash(p, q):
    return p[0] < q[1] and q[0] < p[1]


def strip(line):
    """The translation alone."""
    return MARK.sub(lambda m: m.group(1), line)


def read(line, source):
    """-> the translation, its links [[places in the original], [place in the translation]], and quoted words that are not there."""
    text, at, marks, lost = "", 0, [], []
    hay = plain(source)
    for m in MARK.finditer(line):
        text += line[at:m.start()]
        a = len(text)
        text += m.group(1)
        at = m.end()
        if m.group(1).strip():
            marks.append(((a, len(text)), [q for q in re.split(r"\s*&\s*", m.group(2).strip()) if q]))
    text += line[at:]

    # Which of several equal words is meant? First everything that is certain, then whatever stands nearest to its neighbours.
    wanted, placed = [], {}
    for i, (_, quotes) in enumerate(marks):
        for k, quote in enumerate(quotes):
            m = re.match(r"(.*?)\s*#(\d+)$", quote)
            spots = find(hay, plain(m.group(1) if m else quote).strip())
            nth = int(m.group(2)) if m else 0
            if not spots or nth > len(spots):
                lost.append(quote)
            elif nth or len(spots) == 1:
                placed[i, k] = spots[(nth or 1) - 1]
            else:
                wanted.append((i, k, spots))
    while wanted:
        used, best = list(placed.values()), None
        for item in wanted:
            i, k, spots = item
            free = [s for s in spots if not any(clash(s, u) for u in used)] or spots
            near = []
            for step in range(0, 5):
                near += [(p, 6 * step) for (j, _), p in placed.items() if abs(j - i) == step]
                if near:
                    break
            middle = len(source) * (marks[i][0][0] + marks[i][0][1]) / 2 / max(1, len(text))
            cost = lambda s: min((max(s[0] - p[1], p[0] - s[1], 0) + far for p, far in near), default=abs(s[0] - middle))
            spot = min(free, key=lambda s: (cost(s), s))
            key = (cost(spot), -(spot[1] - spot[0]))
            if best is None or key < best[0]:
                best = (key, item, spot)
        placed[best[1][0], best[1][1]] = best[2]
        wanted.remove(best[1])

    links = []
    for i, (span, quotes) in enumerate(marks):
        there = sorted({placed[i, k] for k in range(len(quotes)) if (i, k) in placed})
        if there:
            links.append([[list(s) for s in there], [list(span)]])
    return text, links, lost


def unmarked(source, links, lang):
    """-> how many words of the original mean something, and those of them that no mark names."""
    seen = [tuple(s) for l in links for s in l[0]]
    if language.spaced(lang):
        words = [m.span() for m in language.WORD.finditer(source) if not language.little(m.group(), lang)]
    else:                                          # no spaces to go by: runs of kanji, katakana or Latin letters
        words = [m.span() for m in re.finditer("[\u30a0-\u30ff\u3400-\u9fff]+|[A-Za-z0-9]+" if language.base(lang) != "th" else "[\u0e00-\u0e7f]{4,}", source)]
    return len(words), [source[a:z] for a, z in words if not any(clash((a, z), s) for s in seen)]


def too_wide(links, source):
    """Marks that swallow whole phrases: a reader who picks one word would see half the sentence light up."""
    out = []
    for places, _ in links:
        words = sum(len(language.WORD.findall(source[a:z])) for a, z in places)
        if words > 4:
            out.append(" & ".join(source[a:z] for a, z in places))
    return out
