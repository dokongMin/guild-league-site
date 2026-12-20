# guild-league-site

길드 리그 매니저(iPhone) 의 App Store 용 공개 안내 페이지. 정적 HTML 세 장, 외부 글꼴·스크립트·추적 없음.

| 파일 | 용도 | App Store Connect 칸 |
|---|---|---|
| `index.html` | 게임 소개 + App Store 링크(출시 전엔 "곧 나와요") | 마케팅 URL (선택) |
| `privacy.html` | 개인정보 처리방침 (한국어 + English summary), 시행일 2026-12-20 | **개인정보 처리방침 URL (필수)** |
| `support.html` | 지원·FAQ·문의 이메일 (한국어 + 짧은 English) | **지원 URL (필수)** |
| `style.css` | 공용 스타일 (시스템 글꼴, 다크 모드, 모바일) | — |

원본은 `_templates/*.html`. 루트의 html 은 `build.py` 가 만든 결과물이니 **직접 고치지 말고 템플릿을 고친 뒤 다시 빌드**한다.
`_config.yml` 이 `README.md` · `site.env` · `build.py` · `_templates/` 를 공개 사이트에서 뺀다.

## 이메일·스토어 주소 넣기 (한 곳)

`site.env` 만 고친다.

```
CONTACT_EMAIL=실제@이메일
APP_STORE_URL=            # 출시 뒤 https://apps.apple.com/kr/app/id... 로 채움
```

```bash
cd ~/Desktop/dokongMin-workspaces/guild-league-site
python3 -I build.py --release   # 이메일이 자리표시(CONTACT_EMAIL)면 멈춘다
grep -c CONTACT_EMAIL index.html privacy.html support.html   # 전부 0 이어야 함
```

## 공개 절차 (토리 확인 뒤)

계정 = GitHub Pages 를 둘 계정(`~/Desktop/.codex-dokongmin.env` 의 `GH_TOKEN` 주인). 아래 `<계정>` 을 그 로그인으로 바꾼다.
토큰은 화면에 찍지 않는다 — `gh` 가 이미 그 계정으로 로그인돼 있는지 `gh auth status` 로만 확인.

1. 위 "이메일 넣기" 를 마치고 `--release` 빌드가 통과했는지 확인.
2. 커밋: `git add -A && git commit -m "이메일 넣기"`
3. 공개 저장소 만들고 올리기 (Pages 무료 플랜은 공개 저장소만 가능):
   ```bash
   gh repo create <계정>/guild-league-site --public \
     --description "길드 리그 매니저 개인정보 처리방침 · 지원" --source . --remote origin --push
   ```
4. Pages 켜기 (main 브랜치 / 루트):
   ```bash
   gh api -X POST repos/<계정>/guild-league-site/pages \
     -f 'source[branch]=main' -f 'source[path]=/'
   ```
   웹으로 하려면: 저장소 → Settings → Pages → Build and deployment → Source "Deploy from a branch" → Branch `main` / `/ (root)` → Save.
5. 1~2분 뒤 배포 확인:
   ```bash
   gh api repos/<계정>/guild-league-site/pages --jq '.status,.html_url'   # built 가 되면 끝
   curl -sI https://<계정>.github.io/guild-league-site/privacy.html | head -1   # HTTP/2 200
   ```
   Settings → Pages 의 **Enforce HTTPS** 가 켜져 있는지 확인 (github.io 는 기본 켜짐).
6. App Store Connect → 앱 → **앱 정보** → 개인정보 처리방침 URL, **버전 페이지** → 지원 URL·마케팅 URL 에 붙여 넣기.

## 결과 주소

| 칸 | 주소 |
|---|---|
| 개인정보 처리방침 URL | `https://<계정>.github.io/guild-league-site/privacy.html` |
| 지원 URL | `https://<계정>.github.io/guild-league-site/support.html` |
| 마케팅 URL (선택) | `https://<계정>.github.io/guild-league-site/` |

`<계정>` 은 소문자로 적는다 (github.io 주소는 소문자).

## 출시 뒤 고칠 때

- 스토어 주소가 생기면 `site.env` 의 `APP_STORE_URL` 을 채우고 다시 빌드 → 커밋 → `git push`.
- 앱이 수집하는 정보가 달라지면(분석·광고·크래시 SDK, Game Center, iCloud 저장 등) **앱 업데이트 전에** `_templates/privacy.html` 을 고치고 시행일을 바꾼다. App Store Connect 의 "앱 개인정보 보호" 답도 같이 바꾼다.
- 구매 복원 단추의 실제 위치·이름이 정해지면 `_templates/support.html` 의 "전체판 안내 화면의 구매 복원" 문장을 맞춘다.
