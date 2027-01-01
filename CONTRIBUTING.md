# Working on Page for Page

The reader is plain HTML, JavaScript and CSS. The skill uses the Python standard library for text sources. Use Python 3.9 or newer. Install the two extra libraries in your development environment to exercise PDF input.

```sh
python -m pip install pypdfium2 Pillow
python -B -m unittest discover -s tests -v
python -B scripts/build_examples.py --check
python -B scripts/package_skill.py
```

The archive in `dist/` contains one `page-for-page/` directory, the skill, the runtime code and its MIT notice. A SHA-256 file is written beside it. Keep the two copies of the license identical so that standalone installations carry the same notice.

## Follow a sentence through the skill

Use an empty working directory or choose a new output path. Run the following from the repository root.

```sh
python skills/page-for-page/scripts/reader.py open examples/after-dark.md --from en --to es --out dist/story
python skills/page-for-page/scripts/reader.py show dist/story 1
```

Write `dist/story/translation/01.txt` in UTF-8. Each line contains the printed sentence number, a tab and the translation. The heading counts as the first sentence. A line with just `=` after the tab deliberately preserves its source.

```text
1	Al anochecer
2	Apagué las luces.
3	Mi sombra se quedó.
4	Saludé con la mano.
5	Me devolvió el saludo.
6	Entonces encendió las luces.
```

```sh
python skills/page-for-page/scripts/reader.py pairs dist/story 1
```

Write `dist/story/marks/01.txt` with the same numbers. A mark links the translated words before the vertical bar to source words after it. Use ` & ` for separate spans, and `word#2` for the second occurrence within a sentence. Repeating a number replaces the previous line for that number.

```text
1	[Al anochecer|After Dark]
2	[Apagué|turned & off] las [luces|lights].
3	[Mi|My] [sombra|shadow] [se quedó|stayed].
4	[Saludé con la mano|I & waved].
5	[Me devolvió el saludo|waved back].
6	[Entonces|Then] [encendió|turned & on] las [luces|lights].
```

```sh
python skills/page-for-page/scripts/reader.py build dist/story 1
```

Open `dist/story/story.html` in a browser. Select **Apagué**, then **lights**. Check the messages from the build. A successful exit means the page was written. Review any gaps, broken marks and words left unchanged. The agent is responsible for the translation and for deciding what belongs together.

## Rebuild and test the public examples

Edit the originals in [examples](examples) or the reader in [skills/page-for-page/assets](skills/page-for-page/assets). Regenerate the standalone readers instead of editing those copies by hand.

```sh
python -B scripts/build_examples.py
python -B scripts/build_examples.py --pdf
```

The text examples are deterministic. PDF rendering can vary with the installed PDFium and WebP libraries. Use `--pdf --check` to compare results when using the same environment. The script reads the original text, PDF and prepared alignments. It never calls a model.

The optional browser smoke test opens each generated file offline, exercises real clicks in both directions and switches between PDF views. Use a separate development environment for Playwright.

```sh
python -m pip install playwright
python -m playwright install chromium
python -B tests/browser_smoke.py chromium
```

You can also install and pass `webkit` and `firefox`. For long mobile passages, check that the preview shows an offscreen match without moving the page, that tapping it reveals the match and that Escape clears the selection.

## Contributions

Please include an original, shareable example, the expected result and the smallest steps that reproduce the issue. For browser issues include the browser, viewport and the two languages. Keep personal documents, generated work folders, credentials and private URLs out of issues and commits. If you add a language, use the same keys in the demo, example builder and browser tests.
