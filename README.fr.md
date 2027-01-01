# Page for Page

[English](README.md) · [日本語](README.ja.md) · [简体中文](README.zh.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português (BR)](README.pt-BR.md) · [한국어](README.ko.md) · **Français** · [Deutsch](README.de.md)

**Choisissez un mot dans l’une ou l’autre langue. Son équivalent s’allume en face.**

[![Quand on choisit « éteint », « turned » et « off » s’allument. Quand on choisit « lights », on revient à « lumière ». Un double-clic sélectionne toute la phrase.](docs/media/after-dark-fr.gif)](https://zano-playlab.github.io/page-for-page/?lang=fr)

Page for Page est une compétence pour Claude Code, Codex et d’autres agents IA. Donnez à votre agent un livre et une langue. Il traduit le texte, relie les mots qui se correspondent et vous remet une page web avec les deux langues côte à côte. C’est un seul fichier HTML. Il fonctionne hors ligne, et la lecture ne demande ni compte ni IA.

**[Essayer avec une courte histoire](https://zano-playlab.github.io/page-for-page/?lang=fr)** · [Voir le film, 48 secondes](https://zano-playlab.github.io/page-for-page/media/page-for-page.mp4)

Cliquez sur **éteint**, à la première ligne. **turned** et **off** s’allument ensemble, même si *the lights* les sépare. Cliquez sur **lights** et vous revenez à **lumière**.

<a id="install"></a>
## Installation

Dans Claude Code, choisissez entre `npx skills add` et le plugin décrit plus bas. Une seule méthode suffit.

La commande suivante nécessite Node.js 22.20+. Exécutez-la dans votre projet, choisissez votre agent, puis ouvrez une nouvelle session.

```sh
npx skills add zano-playlab/page-for-page --skill page-for-page
```

Autres possibilités :

- **Plugin Claude Code.** Exécutez `/plugin marketplace add zano-playlab/page-for-page`, puis `/plugin install page-for-page@page-for-page`.
- **Claude avec compétences personnalisées et exécution de code.** Importez [page-for-page.zip](https://github.com/zano-playlab/page-for-page/releases/latest/download/page-for-page.zip) tel quel, sans le décompresser. [Instructions officielles](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- **À la main.** Copiez le dossier [skills/page-for-page](skills/page-for-page) dans `.claude/skills/` pour Claude Code ou dans `.agents/skills/` pour Codex.

Votre agent doit pouvoir manipuler des fichiers et exécuter Python 3.9 ou plus récent.

## Faire une page avec votre livre

Joignez le livre, ou indiquez son chemin ou son adresse web, et écrivez la langue dans laquelle vous voulez lire.

```text
/page-for-page français
```

Si vous avez installé le plugin Claude Code, utilisez plutôt `/page-for-page:page-for-page français`. Dans Codex, utilisez `$page-for-page français`.

Vous pouvez aussi le demander avec vos mots : « Fais une édition anglais-français de ce livre avec Page for Page. »

C’est votre agent qui traduit : les limites de votre abonnement s’appliquent. Un livre entier prend beaucoup de temps, commencez donc par un chapitre. Vous pouvez lire aussitôt ce qui est prêt et continuer un autre jour.

Les formats acceptés sont EPUB, PDF, DOCX, Markdown, texte brut, pages web enregistrées et articles publics. Les livres Kindle et les autres fichiers protégés contre la copie ne s’ouvrent pas. Les documents numérisés demandent d’abord une reconnaissance de texte. Pour les PDF, installez deux paquets dans le Python de votre agent :

```sh
python -m pip install pypdfium2 Pillow
```

Le PDF garde ses pages, et vous pouvez passer de la page au texte seul. [Voir l’exemple fait à partir d’un PDF.](https://zano-playlab.github.io/page-for-page/read/after-dark-fr-pdf.html) Comparez les colonnes, les tableaux et les titres avec l’original.

## Lire

- Un clic ou un appui sélectionne le mot, deux la phrase, trois le paragraphe. Faites glisser pour choisir un passage. Échap efface la sélection.
- Si vous voulez lire sur un iPad ou une autre tablette, dites-le à votre agent. Il rend la page accessible sur le Wi-Fi de votre domicile pendant trois heures et affiche un code QR pour l’appareil photo. Envoyer le fichier ne suffit pas : l’app Fichiers affiche le texte, mais rien ne s’allume. Toute personne du même réseau qui a l’adresse peut ouvrir la page, alors faites-le chez vous.
- Sur un écran étroit, chaque traduction se place sous son paragraphe. Si l’équivalent est hors de l’écran, un petit aperçu s’affiche. Touchez-le pour y aller.

## Ce qui est vérifié, et ce qui ne l’est pas

Votre agent écrit des repères comme `J’ai [éteint|turned & off] la [lumière|lights].` Les scripts vérifient que les mots marqués figurent dans l’original et comptent combien de mots de l’original ont un équivalent. Ils ne savent pas si une traduction est juste. Relisez vous-même les noms propres, les négations et les expressions idiomatiques. Les phrases non traduites sont signalées dans le texte et gardent l’original sur la page du PDF. Une surbrillance pâle est une supposition tirée des mots voisins.

Pendant son travail, votre agent lit le livre et peut envoyer le texte à son fournisseur. La page terminée contient tout le texte original. Ne la partagez que si vous en avez le droit.

## Exemples

*After Dark*, l’histoire de la démonstration, à côté de sa traduction : [Español](https://zano-playlab.github.io/page-for-page/read/after-dark-es.html) · [日本語](https://zano-playlab.github.io/page-for-page/read/after-dark-ja.html) · [简体中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh.html) · [繁體中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh-tw.html) · [한국어](https://zano-playlab.github.io/page-for-page/read/after-dark-ko.html) · [Português](https://zano-playlab.github.io/page-for-page/read/after-dark-pt-br.html) · [Français](https://zano-playlab.github.io/page-for-page/read/after-dark-fr.html) · [Deutsch](https://zano-playlab.github.io/page-for-page/read/after-dark-de.html)

L’histoire et ses repères sont dans [examples](examples). [CONTRIBUTING.md](CONTRIBUTING.md) (en anglais) explique comment les refaire et les tester.

## Licence

Le logiciel est distribué sous [licence MIT](LICENSE). Cette licence ne couvre ni le film de démonstration ni son affiche. Consultez les [mentions relatives aux images de Pexels et de Mixkit et à la musique](THIRD_PARTY_NOTICES.md). La démonstration utilise la police Literata sous [SIL Open Font License](docs/fonts/OFL.txt).

Si cela vous aide à lire, une étoile sur GitHub permet à d’autres lecteurs de trouver le projet.
