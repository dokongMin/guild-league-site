#!/usr/bin/env python3
"""_templates/*.html 의 자리표시를 site.env 값으로 바꿔 루트에 html 을 만든다.

자리표시
  {{CONTACT_EMAIL}}  -> site.env 의 CONTACT_EMAIL
  {{APP_STORE_URL}}  -> site.env 의 APP_STORE_URL
  <!--if:appstore--> ... <!--/if:appstore-->  APP_STORE_URL 이 있을 때만 남김
  <!--if:soon--> ... <!--/if:soon-->          APP_STORE_URL 이 비었을 때만 남김

사용
  python3 -I build.py            # 미리보기 (이메일이 자리표시여도 만든다)
  python3 -I build.py --release  # 공개 전: 이메일이 진짜가 아니면 실패
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
PLACEHOLDER = "CONTACT_EMAIL"
EMAIL_RE = re.compile(r"^[^@\s<>\"']+@[^@\s<>\"']+\.[^@\s<>\"']+$")
URL_RE = re.compile(r"^https://apps\.apple\.com/\S+$")


def load_env(path):
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def keep_block(text, name, keep):
    pattern = re.compile(r"<!--if:%s-->(.*?)<!--/if:%s-->" % (name, name), re.S)
    return pattern.sub(lambda m: m.group(1) if keep else "", text)


def main():
    release = "--release" in sys.argv[1:]
    env = load_env(ROOT / "site.env")
    email = env.get("CONTACT_EMAIL", "")
    store = env.get("APP_STORE_URL", "")

    if email == PLACEHOLDER or not EMAIL_RE.match(email):
        msg = "CONTACT_EMAIL 이 아직 진짜 이메일이 아니다: %r" % email
        if release:
            sys.exit("멈춤: " + msg)
        print("경고(미리보기): " + msg)
    if store and not URL_RE.match(store):
        sys.exit("멈춤: APP_STORE_URL 은 https://apps.apple.com/ 로 시작해야 한다: %r" % store)

    for src in sorted((ROOT / "_templates").glob("*.html")):
        text = src.read_text(encoding="utf-8")
        text = keep_block(text, "appstore", bool(store))
        text = keep_block(text, "soon", not store)
        text = text.replace("{{CONTACT_EMAIL}}", html.escape(email, quote=True))
        text = text.replace("{{APP_STORE_URL}}", html.escape(store, quote=True))
        left = re.findall(r"\{\{[A-Z_]+\}\}", text)
        if left:
            sys.exit("멈춤: %s 에 바뀌지 않은 자리표시 %s" % (src.name, left))
        (ROOT / src.name).write_text(text, encoding="utf-8")
        print("만듦: " + src.name)


if __name__ == "__main__":
    main()
