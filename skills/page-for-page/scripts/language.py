"""Plain rules about languages: which one is this, where does a sentence end, what is a word.

No models and no dependencies, so the same text is always cut in the same way.
"""
import re
import unicodedata

LETTER = r"[^\W_]"
CJK = "\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"
UNSPACED = {"ja", "zh", "th"}                      # written without spaces between words

# The little words that turn up in any text of a language.
COMMON = {
    "en": "the of and to in is that for with as are this on by from be which we it not was have or an at has their you his her they but my me we said would were him so what",
    "fr": "le la les des et une dans pour qui que est par sur plus au du ce il pas avec sont aux ou elle être cette nous vous ne se son sa ses je me ma mes mon de à tu si mais on tout était avait dit",
    "de": "der die das und zu den mit nicht ist von sich auf für ein eine dem daß im als wie dass des oder hat ich sie er wird werden einer auch bei nach mich mir mein war hatte wenn so noch nur sagte",
    "es": "el la los de que y en un una por con para no es se del las al lo como su sus son más o está este esta pero todo toda tiene yo me mi había era dijo muy cuando si ya",
    "it": "il di che la e un una per non con del della sono le nel si da è i al gli dei alla ha come più anche o delle questo essere ogni io mi se era aveva ma lo disse quando ci",
    "pt": "o a os de que e do da em um uma para com não por se na no as dos das ao é ou mais seu sua são foi como todo tem à pelo eu me meu minha era tinha disse quando ele ela",
    "ca": "el la els les i de que en un una per amb no és es del dels al als seu seva o té tota tot són més com aquest aquesta ha dret",
    "ro": "și în de la a al ale cu pe nu este sau din o un pentru care prin să se sunt orice are dreptul lui ca mai fi au unei",
    "nl": "de het een van en in is dat op te zijn met voor niet aan er ook als bij door of heeft worden wordt naar zich hij ik maar deze",
    "sv": "och att det som en på är av för med till den har de inte om ett men var jag eller i sin rätt skall han kan så från vi",
    "da": "og at det som en på er af for med til den har de ikke om et men var jeg eller i sin ret skal han kan så fra vi enhver efter ved",
    "no": "og at det som en på er av for med til den har de ikke om et men var jeg eller i sin rett skal han kan så fra vi enhver etter ved å",
    "fi": "ja on ei että se hän oli olla joka tai mutta ovat kuin niin sen hänen ole myös kaikki sekä jotka mukaan oikeus jokaisella hänellä tämä mitä",
    "cs": "a v na se je že do s z o to pro jako by i ale podle nebo má právo každý jeho k při být který která není ve jsou aby",
    "sk": "a v na sa je že do s z o to pre ako by aj ale podľa alebo má právo každý jeho k pri byť ktorý ktorá nie je vo sú aby",
    "pl": "w i na z do się nie że to jest o jak po co dla od przez za są ale lub oraz jego ma prawo każdy ze jako który być był",
    "hr": "i u na je se da za od s ili ne su što kao sve ima pravo svatko biti koji koja njegove iz po to bi nije te može ga",
    "hu": "a az és hogy nem is egy van de minden vagy meg ez csak mint kell joga van azt el már ki volt személynek való ha",
    "tr": "ve bir bu için ile de da olarak daha çok gibi olan en ne kadar sonra ya her veya hakkı var değil herkes ki o mi",
    "id": "yang dan di untuk dengan ini dari pada adalah tidak dalam itu akan ke oleh atau setiap orang berhak bahwa karena telah bisa juga saya",
    "ms": "yang dan di untuk dengan ini dari pada adalah tidak dalam itu akan ke oleh atau setiap orang berhak bahawa kerana telah boleh juga saya hendaklah sesiapa kepada tiada",
    "vi": "và của là có được trong cho không một người với các này khi đã để từ như những quyền mọi đều bị hay hoặc tôi",
}
# Letters that only a few languages write.
MARKS = {
    "de": "ßäöü", "fr": "çœêèà", "es": "ñ¿¡", "pt": "ãõç", "ca": "ŀç", "ro": "ăâîșțşţ", "sv": "åäö", "da": "åæø", "no": "åæø",
    "fi": "äö", "cs": "řěůčšžý", "sk": "ľĺŕôäčšž", "pl": "łżźśęąńć", "hr": "đćčšž", "hu": "őűöü", "tr": "ğışİ",
    "vi": "ơưđạảấầẩậắằẳặẹẻẽếềểễệịỉĩọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ",
}
SCRIPTS = [("th", "\u0e00-\u0e7f"), ("he", "\u0590-\u05ff"), ("el", "\u0370-\u03ff\u1f00-\u1fff"), ("hi", "\u0900-\u097f"), ("bn", "\u0980-\u09ff"), ("ta", "\u0b80-\u0bff")]
_SHARED = {}
for _words in COMMON.values():
    for _w in set(_words.split()):
        _SHARED[_w] = _SHARED.get(_w, 0) + 1


def detect(text):
    """The language of a text, as a two-letter code."""
    text = unicodedata.normalize("NFC", text)
    if len(text) > 24000:                          # the first pages of a book are names and imprints: look all over it
        text = " ".join(text[len(text) * i // 40:][:600] for i in range(40))
    count = lambda chars: len(re.findall("[" + chars + "]", text))
    letters = len(re.findall(LETTER, text)) or 1
    if count("\u3041-\u30ff") > letters * 0.08:
        return "ja"
    if count("\uac00-\ud7af") > letters * 0.2:
        return "ko"
    if count("\u4e00-\u9fff") > letters * 0.3:
        return "zh"
    for lang, chars in SCRIPTS:
        if count(chars) > letters * 0.3:
            return lang
    slavic, arabic = count("\u0400-\u04ff"), count("\u0600-\u06ff")
    if slavic > letters * 0.3:
        if count("іїєґІЇЄҐ") > slavic * 0.02:
            return "uk"
        return "bg" if count("ыэёЫЭЁ") < slavic * 0.002 and count("ъЪ") > slavic * 0.005 else "ru"
    if arabic > letters * 0.3:
        if count("ٹڈڑےںھہ") > arabic * 0.03:
            return "ur"
        return "fa" if count("پچژگکی") > arabic * 0.02 else "ar"
    seen = {}
    for word in re.findall(LETTER + "+", text.lower()):
        seen[word] = seen.get(word, 0) + 1
    best, top = "en", 0
    for lang, words in COMMON.items():
        score = sum(seen.get(w, 0) / _SHARED[w] ** 0.7 for w in set(words.split()))
        if lang in MARKS:
            score += min(score + 2, len(re.findall("[" + MARKS[lang] + "]", text, re.I)) * 0.35)
        if score > top:
            best, top = lang, score
    return best


ABBREVIATION = re.compile(
    r"(?:\b(?:et al|etc|e\.g|i\.e|cf|vs|resp|approx|ca|Figs?|Eqs?|Secs?|Tab|Refs?|Ch|Nos?|Vol|pp?|eds?|Dr|Mr|Mrs|Ms|Prof|St|Jr|Sr|Inc|Ltd|Co|Corp|Bros"
    r"|z\.\s?B|d\.\s?h|bzw|usw|Nr|vgl|Abb|M|Mme|Mlle|Sra?|art|cap)\.|(?:^|[\s(])[A-ZÀ-Þ]\.)\s*$")
# "Chapter II." or "3." at the head of a line belongs to what follows it
_LABEL = re.compile(r"\W*(?:(?:chapter|part|book|act|scene|section|kapitel|teil|buch|akt|chapitre|partie|livre|cap[ií]tulo|parte|capitolo|libro)\s+)?(?:\d{1,3}(?:\.\d{1,2})*|[IVXLC]{1,7})\.", re.I)
_STOP = re.compile(r"[.!?…]+[\"”’»«)\]]*(?=\s)|[。！？｡]+[」』）”’)\]]*|…+(?=[" + CJK + "])")


def sentences(text, start=0):
    """[start, end) of every sentence. Lines of verse, addresses and the like stand on their own."""
    out, base = [], start
    lines = text[start:].split("\n")
    if len(lines) < 4 and len(text) < 60 and not any(re.search(r"[^\w\s]\s*$", l) for l in lines[:-1]):
        lines = [text[start:]]                     # the broken lines of a title page are one saying, not verse
    for line in lines:
        start = 0
        for stop in _STOP.finditer(line):
            rest = line[stop.end():].lstrip()
            if not rest:
                break
            if "。" in stop.group() or "！" in stop.group() or "？" in stop.group():
                if stop.group()[-1] in "」』）”’" and re.match("と|って|など|の|は|が|を|に", rest):
                    continue                       # 「はい。」と言った: one sentence
            elif re.match(r"[a-zß-öø-ÿ,;:)\]]", rest) or line[stop.start() - 1:stop.start()].isspace() and stop.group()[0] == ".":        # x1, . . . , xn
                continue
            elif (stop.group()[0] == "." and (ABBREVIATION.search(line[start:stop.start() + 1]) or not start and _LABEL.fullmatch(line[:stop.start() + 1]))):
                continue
            if re.search(LETTER, line[start:stop.end()]):
                _put(out, line, start, stop.end(), base)
                start = stop.end()
        _put(out, line, start, len(line), base)
        base += len(line) + 1
    return out


MARK = re.compile(r"\s*(?:[•●▪◦‣∙]|\(?(?:\d{1,2}|[a-z]|[ivx]{1,4})[.)])\s+(?=\S)")          # the bullet or number of a list item


def _put(out, line, a, z, base):
    body = line[a:z]
    if not re.search(LETTER, body):                # a lone dash or bracket goes with the sentence before it
        if body.strip() and out and out[-1][1] == base + a:
            out[-1] = (out[-1][0], base + a + len(body.rstrip()))
        return
    out.append((base + a + len(body) - len(body.lstrip()), base + a + len(body.rstrip())))


WORD = re.compile(LETTER + r"+(?:[’'\-.‑]" + LETTER + "+)*")


# Articles, pronouns, helper verbs, bare prepositions: words that may go without a counterpart and nobody would miss them.
LITTLE = {
    "en": "the of and to in is that for with as are this on by from be it was have or an a at has their you his her they its if so can may will would "
          "could should do does did been being were had i he she them him me my our your us who whom whose which there these those here such any some "
          "about into onto upon over up down out off away along shall might must going one ones myself yourself himself herself itself ourselves themselves let",
    "de": "der die das des dem den ein eine einer eines einem einen ich du er sie es wir ihr mich dich sich uns euch ihm ihn ihnen mir dir mein meine meiner meines meinem meinen "
          "sein seine seiner seines seinem seinen ihre ihrer ihres ihrem ihren unser unsere dieser diese dieses diesem diesen welcher welche welches ist sind war waren sei wäre bin bist gewesen "
          "hat habe haben hatte hatten hätte wird werden wurde wurden worden würde zu zum zur im am ins ans vom beim in an auf von mit bei und daß dass",
    "fr": "le la les l un une des du de d au aux ce cet cette ces je j tu il elle on nous vous ils elles me m te t se s lui leur leurs y en mon ma mes ton ta tes son sa ses notre votre nos vos "
          "est sont était étaient été être a ont avait avaient avoir ai as sera serait qui que qu dont où ne n c à et",
    "es": "el la los las lo un una unos unas al del de a en y e o yo tú él ella nosotros ellos ellas usted me te se le les nos mi mis tu tus su sus es son era eran fue ser estar está están "
          "estaba ha han había haber que quien",
    "it": "il lo la i gli le l un uno una di d a da in del dello della dell dei degli delle al allo alla all ai agli alle dal dalla nel nella nell sul sulla io tu lui lei noi voi loro mi ti si ci vi ne "
          "mio mia suo sua suoi sue è sono era erano essere ha hanno aveva avere che chi e ed",
    "pt": "o a os as um uma uns umas de do da dos das em no na nos nas ao à aos às por pelo pela eu tu ele ela nós eles elas você me te se lhe lhes meu minha seu sua seus suas é são era eram "
          "foi ser está estava há tem tinha ter que quem e",
    "nl": "de het een van in op te aan ik jij je hij zij ze wij we u hem haar hen hun mij me mijn jouw zijn ons onze is was waren ben bent heeft had hebben hadden wordt werd worden dat die dit deze er en",
}
LITTLE = {lang: set(words.split()) for lang, words in LITTLE.items()}


def little(word, lang):
    word = word.lower().replace("’", "'")
    if base(lang) in LITTLE:
        return re.sub("'(?:s|ve|ll|re|d|m)$", "", word) in LITTLE[base(lang)]
    return word in COMMON.get(base(lang), "").split()


def base(lang):
    """zh-TW is Chinese."""
    return lang.lower().split("-")[0]


def spaced(lang):
    return base(lang) not in UNSPACED
