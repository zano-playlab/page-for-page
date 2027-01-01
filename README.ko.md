# Page for Page

[English](README.md) · [日本語](README.ja.md) · [简体中文](README.zh.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Português (BR)](README.pt-BR.md) · **한국어** · [Français](README.fr.md) · [Deutsch](README.de.md)

**어느 쪽에서든 단어를 고르면 반대쪽의 대응하는 말이 빛납니다.**

[![‘껐다’를 고르면 turned와 off가 함께 빛난다. lights를 고르면 ‘불’로 돌아간다. 두 번 누르면 문장 전체가 선택된다.](docs/media/after-dark-ko.gif)](https://zano-playlab.github.io/page-for-page/?lang=ko)

Claude Code, Codex 같은 AI 도구에 넣어 쓰는 스킬입니다. 책을 주고 읽고 싶은 언어를 알려 주면 AI가 번역하고, 서로 대응하는 말을 이어서, 원문과 번역이 나란히 놓인 웹페이지를 만들어 줍니다. 결과물은 HTML 파일 하나입니다. 오프라인에서도 읽을 수 있고, 읽을 때는 계정도 AI도 필요 없습니다.

**[짧은 이야기로 체험하기](https://zano-playlab.github.io/page-for-page/?lang=ko)** · [영상 보기(48초)](https://zano-playlab.github.io/page-for-page/media/page-for-page.mp4)

첫 줄의 ‘껐다’를 누르면 *the lights*가 사이에 있어도 **turned**와 **off**가 함께 빛납니다. **lights**를 누르면 다시 ‘불’로 돌아갑니다.

<a id="install"></a>
## 설치

Claude Code에서는 `npx skills add`와 아래의 플러그인 설치 방법 중 하나만 선택하세요.

아래 명령을 실행하려면 Node.js 22.20+가 필요합니다. 프로젝트 폴더에서 명령을 실행하고, 사용할 도구를 고른 뒤 새 세션을 시작하세요.

```sh
npx skills add zano-playlab/page-for-page --skill page-for-page
```

다른 방법도 있습니다.

- **Claude Code 플러그인:** `/plugin marketplace add zano-playlab/page-for-page` 명령을 실행한 다음 `/plugin install page-for-page@page-for-page` 명령을 실행합니다.
- **사용자 지정 스킬과 코드 실행을 지원하는 Claude:** [page-for-page.zip](https://github.com/zano-playlab/page-for-page/releases/latest/download/page-for-page.zip)을 압축을 풀지 않고 업로드합니다. [공식 안내](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- **직접 복사:** [skills/page-for-page](skills/page-for-page) 폴더를 Claude Code는 `.claude/skills/`, Codex는 `.agents/skills/`에 넣습니다.

파일을 다룰 수 있고 Python 3.9 이상을 실행할 수 있는 AI 도구가 필요합니다.

## 내 책으로 만들기

책을 첨부하거나 파일 경로나 웹 주소를 알려 주고, 읽고 싶은 언어를 적습니다.

```text
/page-for-page 한국어
```

Claude Code 플러그인을 설치했다면 대신 `/page-for-page:page-for-page 한국어`를 입력하세요. Codex에서는 `$page-for-page 한국어`를 입력하세요.

“Page for Page로 이 책을 영한 대역으로 만들어 줘”처럼 평소 말로 부탁해도 됩니다.

번역은 사용 중인 AI가 하므로 요금제와 사용 한도가 적용됩니다. 책 한 권은 시간이 오래 걸리니 먼저 한 챕터만 해 보세요. 끝난 부분은 바로 읽을 수 있고, 나머지는 다른 날 이어서 할 수 있습니다.

EPUB, PDF, DOCX, Markdown, 텍스트, 저장한 웹페이지, 공개된 기사 주소를 지원합니다. Kindle 등 복사 방지가 걸린 책은 열 수 없습니다. 스캔한 책은 먼저 문자 인식을 해야 합니다. PDF를 쓸 때는 AI가 사용하는 Python에 두 가지 패키지를 설치하세요.

```sh
python -m pip install pypdfium2 Pillow
```

PDF는 원래 지면 그대로 읽을 수 있고, 글만 보는 화면으로 바꿀 수도 있습니다. [PDF로 만든 예시](https://zano-playlab.github.io/page-for-page/read/after-dark-ko-pdf.html)를 보세요. 다단, 표, 제목은 원본과 비교해 확인하세요.

## 읽기

- 한 번 누르면 단어, 두 번은 문장, 세 번은 문단이 선택됩니다. 끌면 원하는 범위를 고를 수 있습니다. Esc 키를 누르면 선택이 해제됩니다.
- iPad 같은 태블릿으로 읽으려면 AI에 “iPad로 읽고 싶어”라고 말하세요. 집 Wi-Fi 안에서 세 시간 동안 페이지를 열어 두고, 카메라로 찍을 QR 코드를 보여 줍니다. 파일만 보내는 것으로는 부족합니다. ‘파일’ 앱에서는 글은 보여도 빛나지 않습니다. 같은 네트워크에서 주소를 아는 사람은 누구나 열 수 있으니 집에서 쓰세요.
- 화면이 좁으면 번역이 각 문단 아래에 놓입니다. 대응하는 말이 화면 밖에 있으면 작은 미리보기가 나오고, 누르면 그곳으로 이동합니다.

## 확인하는 것과 확인하지 않는 것

AI는 `[불|lights]을 [껐다|turned & off].` 같은 표시를 씁니다. 스크립트는 표시한 말이 원문에 있는지 확인하고, 원문의 단어 가운데 얼마나 짝을 찾았는지 셉니다. 번역이 맞는지는 알 수 없습니다. 고유명사, 부정 표현, 관용구는 직접 살펴보세요. 번역이 없는 문장은 글 화면에서 ‘아직 번역하지 않았습니다’라고 표시되고, PDF 지면에서는 원문이 그대로 남습니다. 옅은 색은 가까운 단어로 짐작한 대응입니다.

만드는 동안 AI가 본문을 읽고 제공사에 보낼 수 있습니다. 완성된 페이지에는 원문 전체가 들어 있습니다. 공유할 권리가 있을 때만 공유하세요.

## 예시

체험 페이지의 짧은 이야기 *After Dark*를 여덟 가지 대역으로 읽을 수 있습니다. [Español](https://zano-playlab.github.io/page-for-page/read/after-dark-es.html) · [日本語](https://zano-playlab.github.io/page-for-page/read/after-dark-ja.html) · [简体中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh.html) · [繁體中文](https://zano-playlab.github.io/page-for-page/read/after-dark-zh-tw.html) · [한국어](https://zano-playlab.github.io/page-for-page/read/after-dark-ko.html) · [Português](https://zano-playlab.github.io/page-for-page/read/after-dark-pt-br.html) · [Français](https://zano-playlab.github.io/page-for-page/read/after-dark-fr.html) · [Deutsch](https://zano-playlab.github.io/page-for-page/read/after-dark-de.html)

원문과 표시는 [examples](examples)에 있습니다. 다시 만들고 테스트하는 방법은 [CONTRIBUTING.md](CONTRIBUTING.md)(영어)에 있습니다.

## 라이선스

소프트웨어에는 [MIT 라이선스](LICENSE)가 적용됩니다. 소개 영상과 포스터 이미지에는 MIT 라이선스가 적용되지 않습니다. Pexels와 Mixkit의 영상 자료 및 배경 음악은 [소재 안내](THIRD_PARTY_NOTICES.md)를 참고하세요. 체험 페이지의 글꼴 Literata는 [SIL Open Font License](docs/fonts/OFL.txt)를 따릅니다.

도움이 되었다면 GitHub에서 별을 눌러 주세요.
