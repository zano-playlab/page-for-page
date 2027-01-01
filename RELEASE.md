Give your AI agent a book and a language, and get a web page with both languages side by side. Pick a word on either side and its match lights up on the other.

**[Try it on a short story](https://zano-playlab.github.io/page-for-page/?lang=en)** · [How to install and use it](https://github.com/zano-playlab/page-for-page#install)

- **Claude Code, Codex and other agents.** With Node.js 22.20+, run `npx skills add zano-playlab/page-for-page --skill page-for-page` in your project. Start a new session, attach a book and type `/page-for-page Spanish` (in Codex, `$page-for-page Spanish`).
- **Claude Code plugin.** If you installed the plugin, skip `npx skills add` and use `/page-for-page:page-for-page Spanish`.
- **Claude with custom skills and code execution.** Download `page-for-page.zip` below and upload it as it is, without unpacking it.
- **On an iPad or another tablet.** Tell your agent you want to read there. It shows a QR code that opens the finished page over your home Wi-Fi for three hours.

Your agent does the translating. The skill checks that marked words exist in the original and reports the percentage of source words with a match. It leaves out small words such as articles. Even 100% coverage does not guarantee that the matches or the translation are correct.

Your agent needs Python 3.9 or newer. PDFs also need `pypdfium2` and `Pillow`.

The checksum belongs to the attached ZIP. The source archives GitHub adds contain the whole repository.
