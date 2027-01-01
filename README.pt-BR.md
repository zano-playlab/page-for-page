# Page for Page

[English](README.md) · [日本語](README.ja.md) · [简体中文](README.zh.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · **Português (BR)** · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md)

**Escolha uma palavra em qualquer um dos idiomas. A correspondente se ilumina no outro.**

[![Ao escolher “Apaguei”, “turned” e “off” se iluminam. Ao escolher “lights”, você volta a “luzes”. Dois cliques selecionam a frase inteira.](docs/media/after-dark-pt-br.gif)](https://zano-playlab.github.io/page-for-page/?lang=pt-br)

Page for Page é uma skill para Claude Code, Codex e outros agentes de IA. Dê ao seu agente um livro e um idioma. Ele traduz o texto, liga as palavras correspondentes e entrega uma página web com os dois idiomas lado a lado. É um único arquivo HTML. Funciona offline, e para ler não é preciso conta nem IA.

**[Experimente com um conto curto](https://zano-playlab.github.io/page-for-page/?lang=pt-br)** · [Ver o vídeo, 48 segundos](https://zano-playlab.github.io/page-for-page/media/page-for-page.mp4)

Clique em **Apaguei**, na primeira linha. **turned** e **off** se iluminam juntas, mesmo com *the lights* no meio. Clique em **lights** e você volta a **luzes**.

<a id="install"></a>
## Instalação

No Claude Code, escolha entre `npx skills add` e o plugin descrito abaixo. Não é preciso usar os dois.

O comando a seguir exige Node.js 22.20+. Execute-o no seu projeto, escolha seu agente e abra uma nova sessão.

```sh
npx skills add zano-playlab/page-for-page --skill page-for-page
```

Outras formas de instalar:

- **Como plugin do Claude Code.** Execute `/plugin marketplace add zano-playlab/page-for-page` e depois `/plugin install page-for-page@page-for-page`.
- **No Claude com skills personalizadas e execução de código.** Envie [page-for-page.zip](https://github.com/zano-playlab/page-for-page/releases/latest/download/page-for-page.zip) como está, sem descompactar. [Instruções oficiais](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- **À mão.** Copie a pasta [skills/page-for-page](skills/page-for-page) para `.claude/skills/` no Claude Code ou para `.agents/skills/` no Codex.

Seu agente precisa conseguir trabalhar com arquivos e executar Python 3.9 ou mais recente.

## Faça uma página com o seu livro

Anexe o livro, ou informe o caminho ou o endereço web, e escreva o idioma em que você quer ler.

```text
/page-for-page português
```

Se você instalou o plugin do Claude Code, use `/page-for-page:page-for-page português` no lugar do comando acima. No Codex, use `$page-for-page português`.

Você também pode pedir com suas palavras: “Faça uma edição em inglês e português deste livro com o Page for Page.”

Quem traduz é o seu agente, então valem os limites do seu plano. Um livro inteiro leva muito tempo, então comece por um capítulo. Dá para ler na hora o que já ficou pronto e continuar outro dia.

Aceita EPUB, PDF, DOCX, Markdown, texto, páginas web salvas e artigos públicos. Livros do Kindle e outros arquivos com proteção contra cópia não abrem. Páginas digitalizadas precisam passar primeiro por reconhecimento de texto. Para PDFs, instale dois pacotes no Python que seu agente usa:

```sh
python -m pip install pypdfium2 Pillow
```

O PDF mantém as páginas, e você pode alternar entre a página e o texto. [Veja o exemplo feito a partir de um PDF.](https://zano-playlab.github.io/page-for-page/read/after-dark-pt-br-pdf.html) Compare colunas, tabelas e títulos com o original.

## Para ler

- Um clique ou toque escolhe a palavra, dois a frase, três o parágrafo. Arraste para escolher um trecho. Escape limpa a seleção.
- Se quiser ler em um iPad ou outro tablet, avise o seu agente. Ele disponibiliza a página no Wi-Fi da sua casa por três horas e mostra um código QR para a câmera. Enviar o arquivo não basta: o app Arquivos mostra o texto, mas nada se ilumina. Qualquer pessoa na mesma rede que tenha o endereço pode abrir a página, então use em casa.
- Em uma tela estreita, cada tradução fica abaixo do seu parágrafo. Se a correspondência estiver fora da tela, aparece uma pequena prévia. Toque nela para ir até lá.

## O que é verificado e o que não é

Seu agente escreve marcações como `[Apaguei|turned & off] as [luzes|lights].` Os scripts conferem se as palavras marcadas estão no original e contam quantas palavras do original têm correspondência. Eles não sabem se uma tradução está certa. Confira você mesmo nomes, negações e expressões idiomáticas. Frases sem tradução são indicadas no texto e mantêm o original na página do PDF. Um destaque fraco é um palpite a partir das palavras vizinhas.

Enquanto trabalha, seu agente lê o livro e pode enviar o texto ao provedor. A página pronta contém todo o texto original. Compartilhe só se você tiver esse direito.

## Exemplos

*After Dark*, o conto da demonstração, ao lado da tradução: [Español](https://zano-playlab.github.io/page-for-page/read/after-dark-es.html) · [日本語](https://zano-playlab.github.io/page-for-page/read/after-dark-ja.html) · [简体中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh.html) · [繁體中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh-tw.html) · [한국어](https://zano-playlab.github.io/page-for-page/read/after-dark-ko.html) · [Português](https://zano-playlab.github.io/page-for-page/read/after-dark-pt-br.html) · [Français](https://zano-playlab.github.io/page-for-page/read/after-dark-fr.html) · [Deutsch](https://zano-playlab.github.io/page-for-page/read/after-dark-de.html)

O conto e as marcações estão em [examples](examples). [CONTRIBUTING.md](CONTRIBUTING.md) (em inglês) explica como refazer e testar.

## Licença

A [licença MIT](LICENSE) cobre o software, mas não o vídeo de demonstração nem sua imagem de capa. Consulte as [notas sobre as cenas do Pexels e do Mixkit e a música](THIRD_PARTY_NOTICES.md). A demonstração usa a fonte Literata sob a [SIL Open Font License](docs/fonts/OFL.txt).

Se foi útil para você, uma estrela no GitHub ajuda outros leitores a encontrar o projeto.
