"""Optional end-to-end checks. Run after building both sets of examples."""

from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright


READ = Path(__file__).resolve().parents[1] / "docs" / "read"
WORDS = {
    "ja": ("消した", "明かり"), "zh": ("关了", "灯"), "zh-tw": ("關了", "燈"),
    "es": ("Apagué", "luces"), "pt-br": ("Apaguei", "luzes"), "ko": ("껐다", "불"),
    "fr": ("éteint", "lumière"), "de": ("schaltete", "Licht"),
}

# Find one character so the browser receives actual pointer events at the rendered text.
POINT = """
([selector, word]) => {
  for (const el of document.querySelectorAll(selector)) {
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const node = walker.currentNode, start = node.data.indexOf(word);
      if (start < 0) continue;
      const at = start + Math.floor(word.length / 2), r = document.createRange();
      r.setStart(node, at);
      r.setEnd(node, at + 1);
      const rect = r.getBoundingClientRect();
      return [rect.x + rect.width / 2, rect.y + rect.height / 2];
    }
  }
  throw new Error('Could not locate ' + word);
}
"""


def select(page, selector, word, expected, clicks=1, touch=False):
    x, y = page.evaluate(POINT, [selector, word])
    if touch:
        page.touchscreen.tap(x, y)
    else:
        page.mouse.click(x, y, click_count=clicks, delay=25)
    expect(page.locator("#answer")).to_have_text(expected, timeout=3000)


def read(browser, engine, lang, pdf=False):
    errors, requests = [], []
    width = 1280 if pdf else 390
    touch = not pdf and engine != "firefox"
    page = browser.new_page(offline=True, viewport={"width": width, "height": 844},
                            is_mobile=touch, has_touch=touch, reduced_motion="reduce")
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: requests.append(r.url) if r.url.startswith(("http:", "https:")) else None)
    suffix = "-pdf.html" if pdf else ".html"
    page.goto((READ / ("after-dark-" + lang + suffix)).as_uri())
    expect(page.locator("#tip")).to_be_visible()
    target, noun = WORDS[lang]
    if pdf:
        expect(page.locator("#desk .t").filter(has_text=target).first).to_be_visible()
        select(page, "#desk .t", target, "turned … off")
        page.locator("[data-mode=text]").click()
    source = '.row.p [data-side="0"]'
    translation = '.row.p [data-side="1"]'
    expect(page.locator("main")).to_be_visible()
    select(page, translation, target, "turned … off", touch=touch)
    expect(page.locator("#tip")).to_have_count(0)
    expect(page.locator(".lit.other")).to_have_count(2)
    select(page, source, "lights", noun, touch=touch)
    select(page, source, "turned", page.locator(translation).first.text_content(), 2)
    select(page, source, "waved", page.locator(translation).nth(2).text_content(), 3)
    page.keyboard.press("Escape")
    expect(page.locator("#answer")).to_have_text("")
    if pdf:
        page.locator("[data-mode=pages]").click()
        expect(page.locator("#desk")).to_be_visible()
    assert not errors and not requests, (lang, errors, requests)
    page.close()
    print(engine, lang, "PDF" if pdf else "text", "OK", flush=True)


def main():
    with sync_playwright() as pw:
        for engine in sys.argv[1:] or ["chromium"]:
            browser = getattr(pw, engine).launch(headless=True)
            for lang in WORDS:
                for pdf in [False, True]:
                    read(browser, engine, lang, pdf)
            browser.close()


if __name__ == "__main__":
    main()
