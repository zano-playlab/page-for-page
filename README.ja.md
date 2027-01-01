# Page for Page

[English](README.md) · **日本語** · [简体中文](README.zh.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português (BR)](README.pt-BR.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md)

**どちらの言語でも、単語を選ぶと、反対側の同じところが光ります。**

[![「消した」を選ぶと turned と off が光る。lights を選ぶと「明かり」に戻る。ダブルクリックで一文を選べる。](docs/media/after-dark-ja.gif)](https://zano-playlab.github.io/page-for-page/?lang=ja)

Claude CodeやCodexなどのAIに入れて使うスキルです。本を渡して読みたい言語を伝えると、AIが訳して、対応する語句を結び付け、原文と訳文が左右に並んだWebページを作ります。できるのは1つのHTMLファイルです。オフラインで読めて、読むときにアカウントやAIは要りません。

**[短い話で試す](https://zano-playlab.github.io/page-for-page/?lang=ja)** · [紹介動画を見る（48秒）](https://zano-playlab.github.io/page-for-page/media/page-for-page.mp4)

1行目の「消した」をクリックすると、**turned** と **off** が一緒に光ります。間に *the lights* が挟まっていても、ひとつの表現としてつながっています。**lights** を選ぶと「明かり」に戻れます。

<a id="install"></a>
## 入れ方

Claude Codeでは `npx skills add` と下のプラグインのどちらか一方を使ってください。

次のコマンドにはNode.js 22.20+が必要です。作業フォルダで実行し、使うAIを選んだら、新しいセッションを始めてください。

```sh
npx skills add zano-playlab/page-for-page --skill page-for-page
```

ほかの入れ方もあります。

- **Claude Codeのプラグインとして**　`/plugin marketplace add zano-playlab/page-for-page` を実行し、続けて `/plugin install page-for-page@page-for-page` を実行します。
- **カスタムスキルとコード実行が使えるClaudeで**　[page-for-page.zip](https://github.com/zano-playlab/page-for-page/releases/latest/download/page-for-page.zip) を展開せずにアップロードします。[公式の説明](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- **手でコピー**　[skills/page-for-page](skills/page-for-page) フォルダを、Claude Codeなら `.claude/skills/`、Codexなら `.agents/skills/` に置きます。

ファイルを扱えて、Python 3.9以上を動かせるAIが必要です。

## 自分の本で作る

本を添付するか、ファイルの場所やURLを伝えて、読みたい言語を書きます。

```text
/page-for-page 日本語
```

Claude Codeのプラグインで入れた場合は `/page-for-page:page-for-page 日本語`、Codexでは `$page-for-page 日本語` と入力します。

「Page for Pageで、この本を英語と日本語の対訳にして」のように、普通の言葉で頼むこともできます。

訳すのは使っているAIなので、その料金と利用上限が適用されます。1冊まるごとは時間がかかるため、まず1章から試してください。できたところからすぐ読めて、続きは別の日に進められます。

EPUB、PDF、DOCX、Markdown、テキスト、保存したWebページ、公開されている記事のURLに対応しています。Kindleなど、コピー防止の付いた本は開けません。スキャンした本は、先に文字認識（OCR）が必要です。PDFのときは、AIが使うPythonに次の2つを入れてください。

```sh
python -m pip install pypdfium2 Pillow
```

PDFは元の紙面のまま読めて、文章だけの表示にも切り替えられます。[PDFから作った見本](https://zano-playlab.github.io/page-for-page/read/after-dark-ja-pdf.html)があります。段組み、表、見出しは元のPDFと見比べてください。

## 読む

- クリックかタップ1回で単語、2回で文、3回で段落を選びます。ドラッグすると好きな範囲を選べます。Escキーで解除します。
- iPadなどのタブレットで読むときは、AIに「iPadで読みたい」と伝えてください。家のWi-Fiの中で3時間だけ開けるようにして、カメラで読み取るQRコードを出します。ファイルを送るだけだと、「ファイル」アプリで文章は読めても光りません。同じネットワークでアドレスを知っている人は誰でも開けるので、家で使ってください。
- 幅の狭い画面では、訳文が段落の下に付きます。対応する部分が画面の外にあるときは小さく表示され、タップするとそこへ移ります。

## 確かめていること、いないこと

AIは `[明かり|lights]を[消した|turned & off]。` のような印を書きます。スクリプトは、印を付けた言葉が原文にあるかを確かめ、原文の語のうちどれだけに対応が付いたかを数えます。訳が正しいかどうかは分かりません。固有名詞、否定、慣用句は自分でも見てください。訳していない文は、文章表示では「まだ訳していません」と出て、PDFの紙面では原文のまま残ります。淡い色は、近くの語から推定した対応です。

作るあいだ、AIは本文を読み、提供元に送ることがあります。できたページには原文が全部入っています。共有してよいものだけ共有してください。

## 見本

見本ページの短編「日が暮れて」（After Dark）を、8つの言語の対訳で読めます。[Español](https://zano-playlab.github.io/page-for-page/read/after-dark-es.html) · [日本語](https://zano-playlab.github.io/page-for-page/read/after-dark-ja.html) · [简体中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh.html) · [繁體中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh-tw.html) · [한국어](https://zano-playlab.github.io/page-for-page/read/after-dark-ko.html) · [Português](https://zano-playlab.github.io/page-for-page/read/after-dark-pt-br.html) · [Français](https://zano-playlab.github.io/page-for-page/read/after-dark-fr.html) · [Deutsch](https://zano-playlab.github.io/page-for-page/read/after-dark-de.html)

原文と対応の印は [examples](examples) にあります。作り直し方とテストは [CONTRIBUTING.md](CONTRIBUTING.md)（英語）に書いてあります。

## ライセンス

ソフトウェアは[MITライセンス](LICENSE)で配布しています。紹介動画とポスター画像はMITライセンスの対象外です。PexelsとMixkitの映像素材やAIで生成したBGMについては、[素材の出典と利用条件](THIRD_PARTY_NOTICES.md)をご覧ください。見本ページの書体Literataは[SIL Open Font License](docs/fonts/OFL.txt)で配布されています。

役に立ったら、GitHubでスターを付けてもらえるとうれしいです。
