# Page for Page

[English](README.md) · [日本語](README.ja.md) · **简体中文** · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português (BR)](README.pt-BR.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md)

**在任意一侧选一个词，另一侧对应的词就会亮起来。**

[![选中“关了”，turned 和 off 一起亮起。选中 lights，回到“灯”。双击选中整句。](docs/media/after-dark-zh.gif)](https://zano-playlab.github.io/page-for-page/?lang=zh)

这是给 Claude Code、Codex 等 AI 工具使用的技能。把书交给 AI，告诉它想读的语言，它就会翻译全文，把对应的词句连起来，做成原文与译文左右对照的网页。成品是一个 HTML 文件，离线也能读，阅读时不需要账号，也不需要 AI。

**[用一篇小故事试试](https://zano-playlab.github.io/page-for-page/?lang=zh)** · [观看短片（48 秒）](https://zano-playlab.github.io/page-for-page/media/page-for-page.mp4)

点第一行的“关了”，**turned** 和 **off** 会一起亮起，中间隔着 *the lights* 也没关系。再点 **lights**，就回到“灯”。

<a id="install"></a>
## 安装

如果你用的是 Claude Code，`npx skills add` 和下方的插件安装方式二选一即可。

下面的命令需要 Node.js 22.20+。在项目文件夹里运行，选择你用的工具，然后开始新会话。

```sh
npx skills add zano-playlab/page-for-page --skill page-for-page
```

其他方式：

- **Claude Code 插件**　先运行 `/plugin marketplace add zano-playlab/page-for-page`，再运行 `/plugin install page-for-page@page-for-page`。
- **支持自定义技能和代码执行的 Claude**　直接上传 [page-for-page.zip](https://github.com/zano-playlab/page-for-page/releases/latest/download/page-for-page.zip)，不用解压。[官方说明](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- **手动复制**　把 [skills/page-for-page](skills/page-for-page) 文件夹放进 `.claude/skills/`（Claude Code）或 `.agents/skills/`（Codex）。

你的 AI 工具需要能读写文件，并能运行 Python 3.9 或更高版本。

## 用自己的书做一份

附上书，或者给出文件路径或网址，再写上想读的语言。

```text
/page-for-page 简体中文
```

如果装的是 Claude Code 插件，改用 `/page-for-page:page-for-page 简体中文`。在 Codex 里用 `$page-for-page 简体中文`。

也可以直接说：“用 Page for Page 把这本书做成英中对照。”

翻译由你使用的 AI 完成，会占用你的额度。整本书需要很长时间，请先试一章。做好的部分马上就能读，剩下的可以改天继续。

支持 EPUB、PDF、DOCX、Markdown、纯文本、保存的网页和公开文章的网址。Kindle 等带有复制保护的书无法打开，扫描件需要先做文字识别。处理 PDF 时，请在 AI 使用的 Python 里安装两个包：

```sh
python -m pip install pypdfium2 Pillow
```

PDF 会保留原来的版面，也可以切换成纯文字。[看看由 PDF 做成的例子](https://zano-playlab.github.io/page-for-page/read/after-dark-zh-pdf.html)。分栏、表格和标题请与原文核对。

## 阅读

- 点一下选词，点两下选整句，点三下选整段，拖动可以选任意范围。按 Esc 取消。
- 想在 iPad 等平板上读，请告诉 AI“我想在 iPad 上读”。它会让网页在家里的 Wi-Fi 中开放三个小时，并显示供相机扫描的二维码。只把文件发过去是不够的：“文件”应用能显示文字，但不会亮起。同一网络中知道地址的人都能打开，请在家里使用。
- 屏幕较窄时，译文排在每段原文下面。对应的词不在屏幕内时会显示小预览，点一下就能跳过去。

## 检查了什么，没检查什么

AI 会写下 `我把[灯|lights][关了|turned & off]。` 这样的标记。脚本会确认标记的词出现在原文中，并统计原文有多少词找到了对应。译得对不对，脚本判断不了，专有名词、否定和惯用语请自己看一遍。没有译文的句子在文字视图中会标出，在 PDF 版面中保留原文。浅色表示根据邻近的词推测的对应。

制作时，AI 会读取全文，并可能把内容发送给它的服务商。做好的网页包含完整的原文，请只在你有权分享时才分享。

## 示例

演示用的小故事 *After Dark* 有八种对照版：[Español](https://zano-playlab.github.io/page-for-page/read/after-dark-es.html) · [日本語](https://zano-playlab.github.io/page-for-page/read/after-dark-ja.html) · [简体中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh.html) · [繁體中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh-tw.html) · [한국어](https://zano-playlab.github.io/page-for-page/read/after-dark-ko.html) · [Português](https://zano-playlab.github.io/page-for-page/read/after-dark-pt-br.html) · [Français](https://zano-playlab.github.io/page-for-page/read/after-dark-fr.html) · [Deutsch](https://zano-playlab.github.io/page-for-page/read/after-dark-de.html)

原文和标记都在 [examples](examples) 里。[CONTRIBUTING.md](CONTRIBUTING.md)（英文）说明了如何重新生成和测试。

## 许可

软件采用 [MIT 许可证](LICENSE)。演示短片及其海报不在 MIT 许可范围内。关于 Pexels 和 Mixkit 的视频素材以及配乐，请参阅[素材说明](THIRD_PARTY_NOTICES.md)。演示页面使用的字体 Literata 采用 [SIL Open Font License](docs/fonts/OFL.txt)。

如果对你有帮助，欢迎在 GitHub 上点个星。
