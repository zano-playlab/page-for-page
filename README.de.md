# Page for Page

[English](README.md) · [日本語](README.ja.md) · [简体中文](README.zh.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português (BR)](README.pt-BR.md) · [한국어](README.ko.md) · [Français](README.fr.md) · **Deutsch**

**Wähle ein Wort in einer der beiden Sprachen. Sein Gegenstück leuchtet in der anderen auf.**

[![Bei „schaltete“ leuchten „turned“ und „off“ auf. Bei „lights“ geht es zurück zu „Licht“. Ein Doppelklick wählt den ganzen Satz aus.](docs/media/after-dark-de.gif)](https://zano-playlab.github.io/page-for-page/?lang=de)

Page for Page ist ein Skill für Claude Code, Codex und andere KI-Agenten. Gib deinem Agenten ein Buch und eine Sprache. Er übersetzt den Text, verbindet die passenden Wörter und macht daraus eine Webseite mit beiden Sprachen nebeneinander. Das Ergebnis ist eine einzige HTML-Datei. Sie funktioniert offline, und zum Lesen brauchst du weder ein Konto noch eine KI.

**[Mit einer kurzen Geschichte ausprobieren](https://zano-playlab.github.io/page-for-page/?lang=de)** · [Den Film ansehen, 48 Sekunden](https://zano-playlab.github.io/page-for-page/media/page-for-page.mp4)

Klick in der ersten Zeile auf **schaltete**. **turned** und **off** leuchten zusammen auf, obwohl *the lights* dazwischensteht. Klick auf **lights** und du bist wieder bei **Licht**.

<a id="install"></a>
## Installation

Für Claude Code wählst du entweder `npx skills add` oder das unten beschriebene Plugin. Beides zusammen brauchst du nicht.

Für den folgenden Befehl brauchst du Node.js 22.20+. Führe ihn in deinem Projekt aus, wähle deinen Agenten und öffne eine neue Sitzung.

```sh
npx skills add zano-playlab/page-for-page --skill page-for-page
```

Andere Wege:

- **Als Plugin für Claude Code.** Führe `/plugin marketplace add zano-playlab/page-for-page` aus, danach `/plugin install page-for-page@page-for-page`.
- **In Claude mit eigenen Skills und Codeausführung.** Lade [page-for-page.zip](https://github.com/zano-playlab/page-for-page/releases/latest/download/page-for-page.zip) unverändert hoch, ohne sie zu entpacken. [Offizielle Anleitung](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- **Von Hand.** Kopiere den Ordner [skills/page-for-page](skills/page-for-page) nach `.claude/skills/` für Claude Code oder nach `.agents/skills/` für Codex.

Dein Agent muss mit Dateien arbeiten und Python ab Version 3.9 ausführen können.

## Eine Seite aus deinem eigenen Buch

Hänge das Buch an oder nenne seinen Pfad oder seine Webadresse, und schreib dazu, in welcher Sprache du lesen willst.

```text
/page-for-page Deutsch
```

Mit dem Claude-Code-Plugin gibst du stattdessen `/page-for-page:page-for-page Deutsch` ein, in Codex `$page-for-page Deutsch`.

Du kannst auch mit eigenen Worten darum bitten: „Mach aus diesem Buch mit Page for Page eine englisch-deutsche Ausgabe.“

Übersetzt wird von deinem Agenten, es gelten also die Limits deines Tarifs. Ein ganzes Buch dauert lange, fang deshalb mit einem Kapitel an. Was fertig ist, kannst du sofort lesen, mit dem Rest machst du an einem anderen Tag weiter.

Möglich sind EPUB, PDF, DOCX, Markdown, reiner Text, gespeicherte Webseiten und öffentliche Artikel. Kindle-Bücher und andere Dateien mit Kopierschutz lassen sich nicht öffnen. Scans brauchen vorher eine Texterkennung. Für PDFs installierst du zwei Pakete im Python deines Agenten:

```sh
python -m pip install pypdfium2 Pillow
```

Ein PDF behält seine Seiten, und du kannst zwischen Seite und reinem Text wechseln. [Das Beispiel aus einem PDF ansehen.](https://zano-playlab.github.io/page-for-page/read/after-dark-de-pdf.html) Vergleiche Spalten, Tabellen und Überschriften mit dem Original.

## Lesen

- Einmal klicken oder tippen wählt das Wort aus, zweimal den Satz, dreimal den Absatz. Durch Ziehen wählst du eine Passage aus. Escape hebt die Auswahl auf.
- Wenn du auf einem iPad oder einem anderen Tablet lesen willst, sag es deinem Agenten. Er stellt die Seite drei Stunden lang in deinem WLAN zu Hause bereit und zeigt einen QR-Code für die Kamera. Die Datei zu schicken reicht nicht: Die App „Dateien“ zeigt den Text, aber nichts leuchtet auf. Wer im selben Netz die Adresse kennt, kann die Seite öffnen, nutze das also zu Hause.
- Auf einem schmalen Bildschirm steht jede Übersetzung unter ihrem Absatz. Liegt das Gegenstück außerhalb des Bildschirms, erscheint eine kleine Vorschau. Tipp darauf, um dorthin zu springen.

## Was geprüft wird und was nicht

Dein Agent schreibt Markierungen wie `Ich [schaltete|turned & off] das [Licht|lights] [aus|turned & off].` Die Skripte prüfen, ob die markierten Wörter im Original stehen, und zählen, wie viele Wörter des Originals ein Gegenstück haben. Ob eine Übersetzung stimmt, können sie nicht erkennen. Sieh dir Namen, Verneinungen und Redewendungen selbst an. Sätze ohne Übersetzung sind im Text gekennzeichnet und behalten auf der PDF-Seite das Original. Eine blasse Hervorhebung ist eine Vermutung anhand der Nachbarwörter.

Bei der Arbeit liest dein Agent das Buch und schickt den Text möglicherweise an seinen Anbieter. Die fertige Seite enthält den vollständigen Originaltext. Teile sie nur, wenn du das darfst.

## Beispiele

*After Dark*, die Geschichte aus der Demo, neben ihrer Übersetzung: [Español](https://zano-playlab.github.io/page-for-page/read/after-dark-es.html) · [日本語](https://zano-playlab.github.io/page-for-page/read/after-dark-ja.html) · [简体中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh.html) · [繁體中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh-tw.html) · [한국어](https://zano-playlab.github.io/page-for-page/read/after-dark-ko.html) · [Português](https://zano-playlab.github.io/page-for-page/read/after-dark-pt-br.html) · [Français](https://zano-playlab.github.io/page-for-page/read/after-dark-fr.html) · [Deutsch](https://zano-playlab.github.io/page-for-page/read/after-dark-de.html)

Die Geschichte und ihre Markierungen liegen in [examples](examples). [CONTRIBUTING.md](CONTRIBUTING.md) (auf Englisch) erklärt, wie man sie neu baut und testet.

## Lizenz

Die [MIT-Lizenz](LICENSE) gilt für die Software, nicht für den Demofilm oder sein Vorschaubild. Mehr über die Aufnahmen von Pexels und Mixkit und die Musik erfährst du in den [Hinweisen zu den verwendeten Medien](THIRD_PARTY_NOTICES.md). Die Demo verwendet die Schrift Literata unter der [SIL Open Font License](docs/fonts/OFL.txt).

Wenn dir das beim Lesen hilft, gib dem Projekt einen Stern auf GitHub. So finden es auch andere leichter.
