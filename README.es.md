# Page for Page

[English](README.md) · [日本語](README.ja.md) · [简体中文](README.zh.md) · [繁體中文](README.zh-TW.md) · **Español** · [Português (BR)](README.pt-BR.md) · [한국어](README.ko.md) · [Français](README.fr.md) · [Deutsch](README.de.md)

**Elige una palabra en cualquiera de los dos idiomas. Su equivalente se ilumina en el otro.**

[![Al elegir «Apagué» se iluminan «turned» y «off». Al elegir «lights» vuelves a «luces». Con doble clic se selecciona la oración entera.](docs/media/after-dark-es.gif)](https://zano-playlab.github.io/page-for-page/?lang=es)

Page for Page es una habilidad para Claude Code, Codex y otros agentes de IA. Dale a tu agente un libro y un idioma. El agente traduce el texto, enlaza las palabras que se corresponden y te entrega una página web con los dos idiomas lado a lado. Es un solo archivo HTML. Funciona sin conexión, y para leerlo no hace falta ni cuenta ni IA.

**[Pruébalo con un cuento breve](https://zano-playlab.github.io/page-for-page/?lang=es)** · [Ver el vídeo, 48 segundos](https://zano-playlab.github.io/page-for-page/media/page-for-page.mp4)

Haz clic en **Apagué**, en la primera línea. **turned** y **off** se iluminan a la vez, aunque *the lights* esté en medio. Haz clic en **lights** y vuelves a **luces**.

<a id="install"></a>
## Instalación

En Claude Code, elige entre `npx skills add` y el plugin que se indica más abajo. No necesitas los dos.

Para el siguiente comando necesitas Node.js 22.20+. Ejecútalo en tu proyecto, elige tu agente y abre una sesión nueva.

```sh
npx skills add zano-playlab/page-for-page --skill page-for-page
```

Otras formas de instalarla:

- **Como plugin de Claude Code.** Ejecuta `/plugin marketplace add zano-playlab/page-for-page` y después `/plugin install page-for-page@page-for-page`.
- **En Claude con habilidades personalizadas y ejecución de código.** Sube [page-for-page.zip](https://github.com/zano-playlab/page-for-page/releases/latest/download/page-for-page.zip) tal cual, sin descomprimirlo. [Instrucciones oficiales](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- **A mano.** Copia la carpeta [skills/page-for-page](skills/page-for-page) en `.claude/skills/` para Claude Code o en `.agents/skills/` para Codex.

Tu agente tiene que poder trabajar con archivos y ejecutar Python 3.9 o posterior.

## Haz una página con tu propio libro

Adjunta el libro, o indica su ruta o su dirección web, y escribe el idioma en que quieres leer.

```text
/page-for-page español
```

Si instalaste el plugin de Claude Code, usa `/page-for-page:page-for-page español` en su lugar. En Codex, usa `$page-for-page español`.

También puedes pedirlo con tus palabras: «Haz una edición en inglés y español de este libro con Page for Page».

Quien traduce es tu agente, así que se aplican los límites de tu plan. Un libro entero lleva mucho tiempo, así que empieza por un capítulo. Puedes leer enseguida lo que esté hecho y seguir otro día.

Admite EPUB, PDF, DOCX, Markdown, texto, páginas web guardadas y artículos públicos. Los libros de Kindle y otros archivos con protección anticopia no se abren. Los escaneos necesitan antes un reconocimiento de texto. Para los PDF, instala dos paquetes en el Python que usa tu agente:

```sh
python -m pip install pypdfium2 Pillow
```

El PDF conserva sus páginas, y puedes cambiar entre la página y el texto. [Mira el ejemplo hecho a partir de un PDF.](https://zano-playlab.github.io/page-for-page/read/after-dark-es-pdf.html) Compara columnas, tablas y títulos con el original.

## Para leer

- Un clic o un toque elige la palabra, dos la oración y tres el párrafo. Arrastra para elegir un pasaje. Escape quita la selección.
- Si quieres leer en un iPad u otra tableta, díselo a tu agente. El agente hace accesible la página en la red Wi-Fi de tu casa durante tres horas y muestra un código QR para la cámara. No basta con enviar el archivo: la app Archivos muestra el texto, pero no se ilumina nada. Cualquiera de la misma red que tenga la dirección puede abrirla, así que úsalo en casa.
- En una pantalla estrecha, cada traducción va debajo de su párrafo. Si el equivalente queda fuera de la pantalla, aparece una pequeña vista previa. Tócala para ir allí.

## Qué se comprueba y qué no

Tu agente escribe marcas como `[Apagué|turned & off] las [luces|lights].` Los programas comprueban que las palabras marcadas estén en el original y cuentan cuántas palabras del original tienen equivalente. No pueden saber si una traducción es correcta. Revisa tú los nombres, las negaciones y los modismos. Las oraciones sin traducir se señalan en el texto y conservan el original en la página del PDF. Un resaltado tenue es una suposición a partir de las palabras vecinas.

Mientras trabaja, tu agente lee el libro y puede enviar el texto a su proveedor. La página terminada contiene todo el texto original. Compártela solo si tienes derecho a hacerlo.

## Ejemplos

*After Dark*, el cuento de la demostración, junto a su traducción: [Español](https://zano-playlab.github.io/page-for-page/read/after-dark-es.html) · [日本語](https://zano-playlab.github.io/page-for-page/read/after-dark-ja.html) · [简体中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh.html) · [繁體中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh-tw.html) · [한국어](https://zano-playlab.github.io/page-for-page/read/after-dark-ko.html) · [Português](https://zano-playlab.github.io/page-for-page/read/after-dark-pt-br.html) · [Français](https://zano-playlab.github.io/page-for-page/read/after-dark-fr.html) · [Deutsch](https://zano-playlab.github.io/page-for-page/read/after-dark-de.html)

El cuento y sus marcas están en [examples](examples). [CONTRIBUTING.md](CONTRIBUTING.md) (en inglés) explica cómo rehacerlos y probarlos.

## Licencia

La [licencia MIT](LICENSE) cubre el software, pero no el vídeo de demostración ni su imagen de portada. Consulta las [notas sobre las imágenes de Pexels y Mixkit y la música](THIRD_PARTY_NOTICES.md). La demostración usa la tipografía Literata bajo la [SIL Open Font License](docs/fonts/OFL.txt).

Si te resulta útil, una estrella en GitHub ayuda a que otros lectores lo encuentren.
