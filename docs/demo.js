"use strict";

// [ ] lights a word in the headline. @ stands for a word of the story that the visitor can light with one click.
const messages = {
  en: {
    first: "Pick a [word].", second: "Its [match] lights up.",
    tag: "Page for Page turns a book, an article or a PDF into a web page with both languages side by side.",
    hint: "Click or tap any word below, on either side. Start with @.",
    more: "Double-click for the sentence. Drag for a passage.",
    pdf: "The same story from a PDF", save: "Save this page",
    make: "Make one from your own book",
    step1: "Install the skill in your project with Node.js 22.20+.",
    step2: "Start a new session, attach the book and name a language.",
    codex: "In Codex, type $ instead of /. Your agent does the translating, so try one chapter first.",
    into: "Spanish", guide: "Other ways to install", zip: "Download the ZIP",
    film: "The film. 48 seconds, with sound.",
    license: "Code: MIT", media: "Film and poster: not MIT",
    copy: "Copy", copied: "Copied", failed: "Selected. Press ⌘C or Ctrl+C.",
    privacy: "This demo runs in your browser. When you make your own page, the AI you use reads the file.",
    interface: "Language of this page", translation: "Translation",
  },
  ja: {
    first: "[単語]を選ぶと、", second: "[訳]が光る。",
    tag: "本や記事、PDFを、原文と訳文が左右に並んだWebページにします。",
    hint: "左右どちらの言葉でも選べます。まずは@を押してみてください。",
    more: "ダブルクリックで一文、ドラッグで好きな範囲を選べます。",
    pdf: "PDFから作った版", save: "このページを保存",
    make: "自分の本で作る",
    step1: "Node.js 22.20+を使って、作業フォルダにスキルを入れます。",
    step2: "新しいセッションを始め、本を添付して、読みたい言語を書きます。",
    codex: "Codexでは / の代わりに $ を付けます。訳すのは使っているAIなので、長い本はまず1章から。",
    into: "日本語", guide: "ほかの入れ方", zip: "ZIPをダウンロード",
    film: "紹介動画。48秒、音が出ます。",
    license: "コードはMIT", media: "動画とポスターはMIT対象外",
    copy: "コピー", copied: "コピーしました", failed: "選択しました。⌘CかCtrl+Cでコピーしてください。",
    privacy: "この見本はブラウザの中だけで動きます。自分の本で作るときは、使っているAIが本文を読みます。",
    interface: "表示言語", translation: "訳文の言語",
  },
  zh: {
    first: "选一个[词]，", second: "[译文]就亮起来。",
    tag: "把一本书、一篇文章或一份 PDF 做\u2060成原文与译文左右对照的网页。",
    hint: "在下面的小故事里点任意一个词，左右都行。先点@。",
    more: "双击选中整句，拖动选取任意范围。",
    pdf: "由 PDF 生成的版本", save: "保存这个网页",
    make: "用自己的书做一份",
    step1: "用 Node.js 22.20+ 在项目里安装技能。",
    step2: "开始新会话，附上书，写上想读的语言。",
    codex: "在 Codex 里，把 / 换成 $。翻译由你使用的 AI 完成，书比较长时请先试一章。",
    into: "简体中文", guide: "其他安装方式", zip: "下载 ZIP",
    film: "短片，48 秒，有声音。",
    license: "代码：MIT", media: "短片和海报不适用 MIT 许可",
    copy: "复制", copied: "已复制", failed: "已选中，请按 ⌘C 或 Ctrl+C 复制。",
    privacy: "这个演示只在浏览器中运行。制作自己的网页时，你使用的 AI 会读取文件内容。",
    interface: "界面语言", translation: "译文语言",
  },
  "zh-tw": {
    first: "選一個[詞]，", second: "[譯文]就亮起來。",
    tag: "把一本書、一篇文章或一份 PDF 做\u2060成原文與譯文左右對照的網頁。",
    hint: "在下面的小故事裡點任意一個詞，左右都行。先點@。",
    more: "點兩下選取整句，拖曳選取任意範圍。",
    pdf: "由 PDF 製作的版本", save: "儲存這個網頁",
    make: "用自己的書做一份",
    step1: "用 Node.js 22.20+ 在專案裡安裝技能。",
    step2: "開始新的對話，附上書，寫上想讀的語言。",
    codex: "在 Codex 裡，把 / 換成 $。翻譯由你使用的 AI 完成，篇幅長的書請先試一章。",
    into: "繁體中文", guide: "其他安裝方式", zip: "下載 ZIP",
    film: "短片，48 秒，有聲音。",
    license: "程式碼：MIT", media: "短片與海報不適用 MIT 授權",
    copy: "複製", copied: "已複製", failed: "已選取，請按 ⌘C 或 Ctrl+C 複製。",
    privacy: "這個示範只在瀏覽器中執行。製作自己的網頁時，你使用的 AI 會讀取檔案內容。",
    interface: "介面語言", translation: "譯文語言",
  },
  es: {
    first: "Elige una [palabra].", second: "Se ilumina su [traducción].",
    tag: "Page for Page convierte un libro, un artículo o un PDF en una página web con los dos idiomas lado a lado.",
    hint: "Haz clic en cualquier palabra de abajo o tócala, a un lado o al otro. Empieza por @.",
    more: "Doble clic para la oración. Arrastra para elegir un pasaje.",
    pdf: "El mismo cuento a partir de un PDF", save: "Guardar esta página",
    make: "Haz una con tu propio libro",
    step1: "Instala la habilidad en tu proyecto con Node.js 22.20+.",
    step2: "Abre una sesión nueva, adjunta el libro y escribe el idioma que quieres.",
    codex: "En Codex, escribe $ en lugar de /. Quien traduce es tu IA, así que empieza por un capítulo.",
    into: "español", guide: "Otras formas de instalarla", zip: "Descargar el ZIP",
    film: "El vídeo. 48 segundos, con sonido.",
    license: "Código: MIT", media: "Vídeo y portada: sin licencia MIT",
    copy: "Copiar", copied: "Copiado", failed: "Seleccionado. Pulsa ⌘C o Ctrl+C.",
    privacy: "Esta demostración funciona en tu navegador. Cuando hagas tu propia página, tu IA leerá el archivo.",
    interface: "Idioma de la página", translation: "Traducción",
  },
  "pt-br": {
    first: "Escolha uma [palavra].", second: "A [tradução] se ilumina.",
    tag: "O Page for Page transforma um livro, um artigo ou um PDF em uma página web com os dois idiomas lado a lado.",
    hint: "Clique ou toque em qualquer palavra abaixo, de um lado ou do outro. Comece por @.",
    more: "Dois cliques marcam a frase. Arraste para escolher um trecho.",
    pdf: "O mesmo conto a partir de um PDF", save: "Salvar esta página",
    make: "Faça uma com o seu livro",
    step1: "Instale a skill no seu projeto com Node.js 22.20+.",
    step2: "Abra uma nova sessão, anexe o livro e escreva o idioma que você quer.",
    codex: "No Codex, digite $ no lugar de /. Quem traduz é a sua IA, então comece por um capítulo.",
    into: "português", guide: "Outras formas de instalar", zip: "Baixar o ZIP",
    film: "O vídeo. 48 segundos, com som.",
    license: "Código: MIT", media: "Vídeo e capa: sem licença MIT",
    copy: "Copiar", copied: "Copiado", failed: "Selecionado. Pressione ⌘C ou Ctrl+C.",
    privacy: "Esta demonstração roda no seu navegador. Quando você fizer a sua própria página, a sua IA vai ler o arquivo.",
    interface: "Idioma da página", translation: "Tradução",
  },
  ko: {
    first: "[단어]를 고르면", second: "[번역]이 빛나요.",
    tag: "책이나 기사, PDF를 원문과 번역이 나란히 놓인 웹페이지로 만들어 줍니다.",
    hint: "아래 이야기에서 어느 쪽이든 단어를 눌러 보세요. 먼저 @부터.",
    more: "두 번 누르면 문장, 끌면 원하는 범위가 선택됩니다.",
    pdf: "PDF로 만든 버전", save: "이 페이지 저장",
    make: "내 책으로 만들기",
    step1: "Node.js 22.20+로 프로젝트에 스킬을 설치합니다.",
    step2: "새 세션을 열고 책을 첨부한 뒤 읽고 싶은 언어를 적습니다.",
    codex: "Codex에서는 / 대신 $를 씁니다. 번역은 사용 중인 AI가 하므로 긴 책은 한 챕터부터 시작하세요.",
    into: "한국어", guide: "다른 설치 방법", zip: "ZIP 다운로드",
    film: "소개 영상. 48초, 소리가 나옵니다.",
    license: "코드: MIT", media: "영상과 포스터는 MIT 적용 제외",
    copy: "복사", copied: "복사했습니다", failed: "선택했습니다. ⌘C 또는 Ctrl+C를 누르세요.",
    privacy: "이 체험 페이지는 브라우저 안에서만 작동합니다. 직접 만들 때는 사용 중인 AI가 파일을 읽습니다.",
    interface: "화면 언어", translation: "번역 언어",
  },
  fr: {
    first: "Choisissez un [mot].", second: "Sa [traduction] s’allume.",
    tag: "Page for Page transforme un livre, un article ou un PDF en page web, les deux langues côte à côte.",
    hint: "Cliquez sur un mot ci-dessous ou touchez-le, d’un côté ou de l’autre. Commencez par @.",
    more: "Double-cliquez pour la phrase. Faites glisser pour choisir un passage.",
    pdf: "La même histoire à partir d’un PDF", save: "Enregistrer cette page",
    make: "Faites-en une avec votre livre",
    step1: "Installez la compétence dans votre projet avec Node.js 22.20+.",
    step2: "Ouvrez une nouvelle session, joignez le livre et indiquez la langue voulue.",
    codex: "Dans Codex, tapez $ au lieu de /. C’est votre IA qui traduit : commencez par un chapitre.",
    into: "français", guide: "Autres modes d’installation", zip: "Télécharger le ZIP",
    film: "Le film. 48 secondes, avec le son.",
    license: "Code : MIT", media: "Film et affiche hors licence MIT",
    copy: "Copier", copied: "Copié", failed: "Sélectionné. Appuyez sur ⌘C ou Ctrl+C.",
    privacy: "Cette démonstration fonctionne dans votre navigateur. Quand vous créez votre propre page, votre IA lit le fichier.",
    interface: "Langue de la page", translation: "Traduction",
  },
  de: {
    first: "Wähl ein [Wort].", second: "Die [Übersetzung] leuchtet auf.",
    tag: "Page for Page macht aus einem Buch, einem Artikel oder einem PDF eine Webseite mit beiden Sprachen nebeneinander.",
    hint: "Klick oder tipp unten auf ein beliebiges Wort, links oder rechts. Fang mit @ an.",
    more: "Doppelklick für den Satz. Ziehen für eine Passage.",
    pdf: "Dieselbe Geschichte aus einem PDF", save: "Diese Seite speichern",
    make: "Mach eine Seite aus deinem eigenen Buch",
    step1: "Installiere den Skill mit Node.js 22.20+ in deinem Projekt.",
    step2: "Öffne eine neue Sitzung, hänge das Buch an und nenne die Sprache.",
    codex: "In Codex tippst du $ statt /. Übersetzt wird von deiner KI, also fang mit einem Kapitel an.",
    into: "Deutsch", guide: "Andere Wege zur Installation", zip: "ZIP herunterladen",
    film: "Der Film. 48 Sekunden, mit Ton.",
    license: "Code: MIT", media: "Film und Poster: keine MIT-Lizenz",
    copy: "Kopieren", copied: "Kopiert", failed: "Ausgewählt. Drück ⌘C oder Strg+C.",
    privacy: "Diese Demo läuft in deinem Browser. Wenn du eine eigene Seite machst, liest deine KI die Datei.",
    interface: "Sprache der Seite", translation: "Übersetzung",
  },
};

const REPOSITORY = "https://github.com/zano-playlab/page-for-page";
const words = { ja: "消した", zh: "关了", "zh-tw": "關了", es: "Apagué", "pt-br": "Apaguei", ko: "껐다", fr: "éteint", de: "schaltete" };
const byId = id => document.getElementById(id);
const ui = byId("ui"), pair = byId("pair"), book = byId("book"), demo = document.createElement("button");
demo.type = "button";
const has = (obj, key) => Object.prototype.hasOwnProperty.call(obj, key);
function language(tag) {
  const id = tag.toLowerCase().replaceAll("_", "-"), base = id.split("-")[0];
  if (/^zh-(tw|hk|mo|hant)/.test(id)) return "zh-tw";
  return base === "pt" ? "pt-br" : has(messages, base) ? base : "en";
}
const query = new URL(location.href).searchParams;
ui.value = language(query.get("lang") || navigator.language || "en");
const preferredPair = () => ui.value === "en" ? "es" : ui.value;
pair.value = has(words, query.get("pair")) ? query.get("pair") : preferredPair();
let observer;

/** "Pick a [word]." -> the text with the word lit */
function lit(el, text) {
  el.replaceChildren(...text.split(/[[\]]/).map((part, i) => {
    if (i % 2 === 0) return part;
    const mark = document.createElement("mark");
    mark.textContent = part;
    return mark;
  }));
}
function openBook() {
  const file = "read/after-dark-" + pair.value;
  demo.textContent = words[pair.value];
  demo.lang = pair.value;
  demo.disabled = true;
  book.title = "After Dark, English / " + pair.options[pair.selectedIndex].textContent;
  byId("save").href = file + ".html";
  byId("pdf").href = file + "-pdf.html";
  observer?.disconnect();
  if (book.src !== new URL(file + ".html", location.href).href) book.src = file + ".html"; else demo.disabled = false;
}
function translate() {
  const msg = messages[ui.value];
  document.documentElement.lang = ui.value;
  ui.setAttribute("aria-label", msg.interface);
  pair.setAttribute("aria-label", msg.translation);
  lit(byId("first"), msg.first);
  lit(byId("second"), msg.second);
  for (const key of ["tag", "more", "pdf", "save", "make", "step1", "step2", "codex", "guide", "zip", "film", "license", "media", "privacy"]) byId(key).textContent = msg[key];
  const [before, after] = msg.hint.split("@");
  byId("hint").replaceChildren(before, demo, after);
  byId("ask").textContent = "/page-for-page " + msg.into;
  for (const button of document.querySelectorAll("[data-copy]")) button.textContent = msg.copy;
  const guide = { en: "", "zh-tw": ".zh-TW", "pt-br": ".pt-BR" }[ui.value] ?? "." + ui.value;
  byId("guide").href = REPOSITORY + "/blob/main/README" + guide + ".md#install";
  openBook();
}
function remember() {
  const url = new URL(location.href);
  url.searchParams.set("lang", ui.value);
  url.searchParams.set("pair", pair.value);
  try { history.replaceState(null, "", url) } catch { /* file readers may restrict history */ }
}
ui.onchange = () => { pair.value = preferredPair(); translate(); remember() };
pair.onchange = () => { openBook(); remember() };
book.onload = () => {
  const doc = book.contentDocument, main = doc?.querySelector("main");
  if (!main) return;
  doc.getElementById("tip")?.remove();                  // this page explains the controls already
  main.style.paddingBottom = "18px";                    // the frame is exactly as tall as the story, so only this page scrolls
  const resize = () => { book.style.height = Math.ceil(main.offsetTop + main.offsetHeight) + "px" };
  observer = new ResizeObserver(resize);
  observer.observe(main);
  resize();
  demo.disabled = false;
};

// Selects real text in the generated page, so that its own reader does all the lighting.
demo.onclick = () => {
  const doc = book.contentDocument, el = doc?.querySelector('.row.p [data-side="1"]'), word = words[pair.value];
  if (!el) return;
  const walker = doc.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode, at = node.data.indexOf(word);
    if (at === -1) continue;
    book.contentWindow.focus();
    doc.getSelection().setBaseAndExtent(node, at, node, at + word.length);
    el.parentElement.scrollIntoView({ block: "nearest" });
    break;
  }
};
for (const button of document.querySelectorAll("[data-copy]")) {
  let timer;
  button.onclick = async () => {
    const code = byId(button.dataset.copy);
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.textContent = messages[ui.value].copied;
    } catch {
      getSelection().selectAllChildren(code);
      button.textContent = messages[ui.value].failed;
    }
    clearTimeout(timer);
    timer = setTimeout(() => { button.textContent = messages[ui.value].copy }, 2400);
  };
}
translate();
