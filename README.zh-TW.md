# Page for Page

[English](README.md) · [日本語](README.ja.md) · [简体中文](README.zh.md) · **繁體中文** · [Español](README.es.md) · [Português (BR)](README.pt-BR.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md)

**在任一邊選一個詞，另一邊對應的詞就會亮起來。**

[![選取「關了」，turned 和 off 一起亮起。選取 lights，回到「燈」。點兩下選取整句。](docs/media/after-dark-zh-tw.gif)](https://zano-playlab.github.io/page-for-page/?lang=zh-tw)

這是給 Claude Code、Codex 等 AI 工具使用的技能。把書交給 AI，告訴它想讀的語言，它就會翻譯全文，把對應的詞句連起來，做成原文與譯文左右對照的網頁。成品是一個 HTML 檔案，離線也能讀，閱讀時不需要帳號，也不需要 AI。

**[用一篇小故事試試](https://zano-playlab.github.io/page-for-page/?lang=zh-tw)** · [觀看短片（48 秒）](https://zano-playlab.github.io/page-for-page/media/page-for-page.mp4)

點第一行的「關了」，**turned** 和 **off** 會一起亮起，中間隔著 *the lights* 也沒關係。再點 **lights**，就回到「燈」。

<a id="install"></a>
## 安裝

如果你用的是 Claude Code，用 `npx skills add` 或安裝下方的外掛就好，不需要兩種都裝。

下列指令需要 Node.js 22.20+。在專案資料夾裡執行，選擇你用的工具，再開始新的對話。

```sh
npx skills add zano-playlab/page-for-page --skill page-for-page
```

其他方式：

- **Claude Code 外掛**　先執行 `/plugin marketplace add zano-playlab/page-for-page`，再執行 `/plugin install page-for-page@page-for-page`。
- **支援自訂技能和程式碼執行的 Claude**　直接上傳 [page-for-page.zip](https://github.com/zano-playlab/page-for-page/releases/latest/download/page-for-page.zip)，不用解壓縮。[官方說明](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- **手動複製**　把 [skills/page-for-page](skills/page-for-page) 資料夾放進 `.claude/skills/`（Claude Code）或 `.agents/skills/`（Codex）。

你的 AI 工具要能讀寫檔案，並能執行 Python 3.9 或更新的版本。

## 用自己的書做一份

附上書，或給出檔案路徑或網址，再寫上想讀的語言。

```text
/page-for-page 繁體中文
```

如果安裝的是 Claude Code 外掛，請改用 `/page-for-page:page-for-page 繁體中文`。在 Codex 裡用 `$page-for-page 繁體中文`。

也可以直接說：「用 Page for Page 把這本書做成英中對照。」

翻譯由你使用的 AI 完成，會占用你的額度。整本書需要很長時間，請先試一章。做好的部分馬上就能讀，剩下的可以改天繼續。

支援 EPUB、PDF、DOCX、Markdown、純文字、儲存的網頁和公開文章的網址。Kindle 等有防拷保護的書無法開啟，掃描檔要先做文字辨識。處理 PDF 時，請在 AI 使用的 Python 裡安裝兩個套件：

```sh
python -m pip install pypdfium2 Pillow
```

PDF 會保留原本的版面，也可以切換成純文字。[看看由 PDF 做成的例子](https://zano-playlab.github.io/page-for-page/read/after-dark-zh-tw-pdf.html)。分欄、表格和標題請與原文核對。

## 閱讀

- 點一下選詞，點兩下選整句，點三下選整段，拖曳可以選任意範圍。按 Esc 取消。
- 想在 iPad 等平板上讀，請告訴 AI「我想在 iPad 上讀」。它會讓網頁在家裡的 Wi-Fi 中開放三個小時，並顯示供相機掃描的 QR 碼。只把檔案傳過去並不夠：「檔案」App 能顯示文字，但不會亮起。同一網路中知道網址的人都能開啟，請在家裡使用。
- 螢幕較窄時，譯文排在每段原文下面。對應的詞不在畫面內時會顯示小預覽，點一下就能跳過去。

## 檢查了什麼，沒檢查什麼

AI 會寫下 `我把[燈|lights][關了|turned & off]。` 這樣的標記。程式會確認標記的詞出現在原文中，並統計原文有多少詞找到了對應。譯得對不對，程式無法判斷，專有名詞、否定和慣用語請自己看一遍。沒有譯文的句子在文字檢視中會標出，在 PDF 版面中保留原文。淺色表示根據鄰近的詞推測的對應。

製作時，AI 會讀取全文，並可能把內容傳送給它的服務商。做好的網頁包含完整的原文，請只在你有權分享時才分享。

## 範例

示範用的小故事 *After Dark* 有八種對照版：[Español](https://zano-playlab.github.io/page-for-page/read/after-dark-es.html) · [日本語](https://zano-playlab.github.io/page-for-page/read/after-dark-ja.html) · [简体中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh.html) · [繁體中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh-tw.html) · [한국어](https://zano-playlab.github.io/page-for-page/read/after-dark-ko.html) · [Português](https://zano-playlab.github.io/page-for-page/read/after-dark-pt-br.html) · [Français](https://zano-playlab.github.io/page-for-page/read/after-dark-fr.html) · [Deutsch](https://zano-playlab.github.io/page-for-page/read/after-dark-de.html)

原文和標記都在 [examples](examples) 裡。[CONTRIBUTING.md](CONTRIBUTING.md)（英文）說明了如何重新產生和測試。

## 授權

軟體採用 [MIT 授權條款](LICENSE)。示範短片及其海報不在 MIT 授權範圍內。關於 Pexels 和 Mixkit 的影片素材以及配樂，請參閱[素材說明](THIRD_PARTY_NOTICES.md)。示範頁面使用的字型 Literata 採用 [SIL Open Font License](docs/fonts/OFL.txt)。

如果對你有幫助，歡迎在 GitHub 給顆星。
