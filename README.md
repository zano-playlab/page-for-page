# Page for Page

**English** · [日本語](README.ja.md) · [简体中文](README.zh.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português (BR)](README.pt-BR.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md)

**Pick a word in either language. Its match lights up in the other.**

[![Selecting “Apagué” lights up “turned” and “off”. Selecting “lights” leads back to “luces”. A double-click selects the whole sentence.](docs/media/after-dark-es.gif)](https://zano-playlab.github.io/page-for-page/?lang=en)

Page for Page is a skill for Claude Code, Codex and other AI agents. Give your agent a book and a language. It translates the text, ties the matching words together and hands you a web page with both languages side by side. The page is a single HTML file. It works offline, and you need no account and no AI to read it.

**[Try it on a short story](https://zano-playlab.github.io/page-for-page/?lang=en)** · [Watch the film, 48 seconds](https://zano-playlab.github.io/page-for-page/media/page-for-page.mp4)

Click **Apagué** in the first line. **turned** and **off** light up together, even with *the lights* between them. Click **lights** and you are back at **luces**.

## Install

In Claude Code, choose either `npx skills add` or the plugin below, not both.

The command below requires Node.js 22.20+. Run it in your project, choose your agent when it asks, then start a new session.

```sh
npx skills add zano-playlab/page-for-page --skill page-for-page
```

Other ways to install:

- **Claude Code plugin.** Run `/plugin marketplace add zano-playlab/page-for-page`, then `/plugin install page-for-page@page-for-page`.
- **Claude with custom skills and code execution.** Upload [page-for-page.zip](https://github.com/zano-playlab/page-for-page/releases/latest/download/page-for-page.zip) as it is, without unpacking it. [How to add a skill](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- **By hand.** Copy the folder [skills/page-for-page](skills/page-for-page) into `.claude/skills/` for Claude Code or `.agents/skills/` for Codex.

Your agent has to be able to work with files and run Python 3.9 or newer.

## Make a page from your own book

Attach the book, or give its path or web address, and name the language you want to read in.

```text
/page-for-page Spanish
```

With the Claude Code plugin, use `/page-for-page:page-for-page Spanish` instead. In Codex, use `$page-for-page Spanish`.

You can also ask in your own words, for example: “Make an English–Spanish edition of this book with Page for Page.”

Your agent does the translating, so your plan and its limits apply. A whole book takes a long time, so start with one chapter. You can read the finished part right away and continue on another day.

Page for Page takes EPUB, PDF, DOCX, Markdown, plain text, saved web pages and public articles. Kindle books and other copy-protected files won’t open. Scanned pages need text recognition first. For PDFs, install two packages in the Python your agent uses:

```sh
python -m pip install pypdfium2 Pillow
```

A PDF keeps its pages, and you can switch between the page and the plain text. [See the example made from a PDF.](https://zano-playlab.github.io/page-for-page/read/after-dark-es-pdf.html) Check columns, tables and headings against the original.

## Read it

- Click or tap once for the word, twice for the sentence, three times for the paragraph. Drag to choose a passage. Escape clears it.
- If you want to read on an iPad or another tablet, tell your agent. It makes the page available on your home Wi-Fi for three hours and shows a QR code for the camera. Sending the file is not enough: the Files app shows the text, but nothing lights up. Anyone on the same network who has the address can open the page, so use it at home.
- On a narrow screen, each translation appears below its paragraph. If the match is off the screen, a small preview shows it. Tap the preview to go there.

## What is checked, and what is not

Your agent writes marks such as `[Apagué|turned & off] las [luces|lights].` The scripts check that the marked words are in the original and count how many words of the original have a match. They cannot tell whether a translation is right. Look at names, negations and idioms yourself. In the text view, sentences without a translation are labelled. On a PDF page they stay in the original language. A faint highlight is a guess from the neighbouring words.

While it works, your agent reads the book and may send the text to its provider. The finished page contains the full original text. Share it only if you have the right to.

## Examples

*After Dark*, the short story from the demo, next to its translation: [Español](https://zano-playlab.github.io/page-for-page/read/after-dark-es.html) · [日本語](https://zano-playlab.github.io/page-for-page/read/after-dark-ja.html) · [简体中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh.html) · [繁體中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh-tw.html) · [한국어](https://zano-playlab.github.io/page-for-page/read/after-dark-ko.html) · [Português](https://zano-playlab.github.io/page-for-page/read/after-dark-pt-br.html) · [Français](https://zano-playlab.github.io/page-for-page/read/after-dark-fr.html) · [Deutsch](https://zano-playlab.github.io/page-for-page/read/after-dark-de.html)

The story and all its marks are in [examples](examples). [CONTRIBUTING.md](CONTRIBUTING.md) explains how to rebuild and test them.

## License

The [MIT License](LICENSE) covers the software, not the demo film or its poster. See the [third-party notices](THIRD_PARTY_NOTICES.md) for details on the Pexels and Mixkit footage and the music. The demo uses Literata under the [SIL Open Font License](docs/fonts/OFL.txt).

If this helps you read something, a star makes it easier for other readers to find.
