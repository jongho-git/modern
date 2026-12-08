"""기능 중심 테스트의 공용 부품.

- 테스트 DB에 원본 서버와 같은 예제 데이터(bakerydemo/base/fixtures/bakerydemo.json)를 넣는다.
- 화면은 유저가 보는 글 · 순서 · 링크로만 읽는다. HTML 클래스나 화면 뒤 부품에는 기대지 않는다.
- observe_*() 가 한 기능의 「지금 동작」을 dict로 돌려준다. 기대값 담기(capture_expected.py)와
  테스트가 같은 함수를 써서, 같은 방법으로 읽은 값끼리 견준다.
"""
import datetime as _dt
import json
import os
import re
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

from bs4 import BeautifulSoup
from django.conf import settings
from django.core import mail
from django.core.management import call_command
from django.test import TestCase, override_settings

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_DIR = Path(__file__).resolve().parent / "expected"


def expected_dir():
    """보통은 tests/expected/. 시험용으로 담은 폴더를 읽을 때만 EXPECTED_DIR 환경 변수로 바꾼다."""
    return Path(os.environ.get("EXPECTED_DIR") or EXPECTED_DIR)
FIXTURE = ROOT / "bakerydemo" / "base" / "fixtures" / "bakerydemo.json"
FIXTURE_MEDIA = ROOT / "bakerydemo" / "base" / "fixtures" / "media"

# 시각에 따라 바뀌는 값(매장 영업 상태)을 읽을 고정 시각. 서버 시각(시간대 없음) 기준이다.
FIXED_TIMES = {
    "2026-12-06 일 10:00": _dt.datetime(2026, 12, 6, 10, 0),
    "2026-12-07 월 10:00": _dt.datetime(2026, 12, 7, 10, 0),
    "2026-12-07 월 23:00": _dt.datetime(2026, 12, 7, 23, 0),
    "2026-12-08 화 10:00": _dt.datetime(2026, 12, 8, 10, 0),
    "2026-12-10 목 10:00": _dt.datetime(2026, 12, 10, 10, 0),
    "2026-12-11 금 10:00": _dt.datetime(2026, 12, 11, 10, 0),
}

SEARCH_QUERIES = ["bread", "Reykjavik", "sourdough", "pie", "Iceland", "zzzz-nothing", ""]

CONTACT_INPUT = {
    "Subject": "Upgrade test",
    "Your Name": "Tester",
    "Your Email": "tester@example.com",
    "Purpose": "Question",
    "Body": "Does the contact form still work?",
}


# ---------------------------------------------------------------- 데이터

_media_dir = None


def _media_root():
    """예제 이미지 원본을 임시 폴더에 복사해 쓴다(실제 media 폴더를 건드리지 않는다)."""
    global _media_dir
    if _media_dir is None:
        _media_dir = tempfile.mkdtemp(prefix="bakery-test-media-")
        shutil.copytree(FIXTURE_MEDIA, _media_dir, dirs_exist_ok=True)
    return _media_dir


class SiteTestCase(TestCase):
    """원본 서버와 같은 예제 데이터를 넣은 테스트."""

    @classmethod
    def setUpClass(cls):
        cls._media_override = override_settings(MEDIA_ROOT=_media_root())
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()

    @classmethod
    def setUpTestData(cls):
        load_example_data()


def load_example_data():
    """load_initial_data 명령과 같은 순서로 예제 데이터를 넣는다(미디어 복사만 빼고)."""
    from django.apps import apps

    Site = apps.get_model("wagtailcore", "Site")
    Page = apps.get_model("wagtailcore", "Page")
    Site.objects.filter(hostname="localhost").delete()
    Page.objects.filter(title="Welcome to your new Wagtail site!").delete()
    call_command("loaddata", str(FIXTURE), verbosity=0)
    call_command("update_index", verbosity=0, stdout=open(os.devnull, "w"))


# ---------------------------------------------------------------- 화면 읽기

def soup_of(response):
    return BeautifulSoup(response.content.decode("utf-8"), "html.parser")


def _words(text):
    return re.sub(r"\s+", " ", text).strip()


def visible_texts(node):
    """유저에게 보이는 글 조각을 화면 순서대로."""
    out = []
    for s in node.find_all(string=True):
        if s.parent.name in ("script", "style", "head", "title", "noscript"):
            continue
        t = _words(str(s))
        if t:
            out.append(t)
    return out


def links(node):
    return [[_words(a.get_text(" ")), a.get("href")] for a in node.find_all("a") if a.get("href")]


def main_content(soup):
    """머리(banner) · 메뉴 · 빵 부스러기 · 꼬리(contentinfo)를 뺀 본문."""
    soup = BeautifulSoup(str(soup), "html.parser")
    for el in soup.find_all(attrs={"role": ["banner", "contentinfo", "navigation"]}):
        el.decompose()
    for el in soup.find_all("nav"):
        el.decompose()
    return soup.body or soup


def between(texts, start, end=None):
    """글 조각 목록에서 start 다음부터 end 앞까지."""
    if start not in texts:
        return None
    rest = texts[texts.index(start) + 1:]
    if end and end in rest:
        rest = rest[: rest.index(end)]
    return rest


def primary_menu(soup):
    nav = soup.find("nav", attrs={"aria-label": re.compile("Primary", re.I)})
    return nav, (links(nav) if nav else None)


@contextmanager
def frozen_now(when):
    """매장 영업 판단이 읽는 「지금」을 고정한다."""
    import bakerydemo.locations.models as loc

    class FixedDateTime(_dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return when if tz is None else when.replace(tzinfo=tz)

    with mock.patch.object(loc, "datetime", FixedDateTime):
        yield


# ---------------------------------------------------------------- 기능마다 「지금 동작」

def observe_menu(client):
    home = soup_of(client.get("/"))
    nav, menu = primary_menu(home)
    toggle = None
    for b in home.find_all("button"):
        if "Toggle navigation" in visible_texts(b):
            toggle = {
                "label": " ".join(visible_texts(b)),
                "opens_menu": bool(nav) and b.get("data-target") == "#" + (nav.get("id") or ""),
            }
    pages = {}
    for _, href in menu:
        r = client.get(href)
        _, m = primary_menu(soup_of(r)) if r.status_code == 200 else (None, None)
        pages[href] = {"status": r.status_code, "menu": m}
    return {"home_menu": menu, "toggle": toggle, "pages": pages}


def observe_blog(client):
    index = soup_of(client.get("/blog/"))
    body = main_content(index)
    all_links = links(body)
    tag_links = [l for l in all_links if "/tags/" in (l[1] or "")]
    post_links = [l for l in all_links if "/tags/" not in (l[1] or "")]
    by_tag = {}
    for text, href in tag_links:
        r = client.get(href)
        b = main_content(soup_of(r))
        by_tag[href] = {
            "status": r.status_code,
            "posts": [l for l in links(b) if "/tags/" not in (l[1] or "")],
        }
    missing = client.get("/blog/tags/no-such-tag/", follow=True)
    return {
        "posts": post_links,
        "tags": tag_links,
        "by_tag": by_tag,
        "missing_tag": {
            "redirects": [list(x) for x in missing.redirect_chain],
            "message": [t for t in visible_texts(soup_of(missing)) if "no blog posts tagged" in t],
        },
    }


def observe_breads(client):
    breads, page, seen = [], 1, set()
    while True:
        r = client.get("/breads/", {"page": page})
        hrefs = [h for _, h in links(main_content(soup_of(r))) if h.startswith("/breads/") and h != "/breads/" and "?" not in h]
        new = [h for h in hrefs if h not in seen]
        if not new:
            break
        for h in new:
            seen.add(h)
            texts = visible_texts(main_content(soup_of(client.get(h))))
            breads.append({
                "url": h,
                "origin": (between(texts, "Origin") or [None])[0],
                "type": (between(texts, "Type") or [None])[0],
            })
        page += 1
    return {"breads": breads}


def _location_urls(client):
    return [h for _, h in links(main_content(soup_of(client.get("/locations/"))))
            if h.startswith("/locations/") and h != "/locations/"]


def observe_location_hours(client):
    out = {}
    for h in dict.fromkeys(_location_urls(client)):
        texts = visible_texts(main_content(soup_of(client.get(h))))
        out[h] = between(texts, "Opening hours", "Address")
    return {"order": list(dict.fromkeys(_location_urls(client))), "hours": out}


STATUS_WORDS = ("currently open", "currently closed")


def observe_location_status(client):
    urls = list(dict.fromkeys(_location_urls(client)))
    out = {}
    for label, when in FIXED_TIMES.items():
        with frozen_now(when):
            out[label] = {}
            for h in urls:
                texts = visible_texts(soup_of(client.get(h)))
                out[label][h] = [t for t in texts if any(w in t for w in STATUS_WORDS)]
    return out


def observe_search(client):
    out = {}
    for q in SEARCH_QUERIES:
        r = client.get("/search/", {"q": q})
        body = main_content(soup_of(r))
        out[q] = {"status": r.status_code, "texts": visible_texts(body), "links": links(body)}
    # 헤더 검색창은 /search 로 보낸다(끝에 / 없음).
    r = client.get("/search", {"q": "bread"}, follow=True)
    out["header form /search?q=bread"] = {
        "status": r.status_code,
        "links": links(main_content(soup_of(r))),
    }
    return out


def _contact_post_data(soup):
    form = soup.find("form", attrs={"method": re.compile("post", re.I)})
    data = {}
    for label in form.find_all("label"):
        name = label.get("for", "")
        field = form.find(id=name)
        key = _words(label.get_text(" ")).rstrip(":").strip()
        if field is None or key not in CONTACT_INPUT:
            continue
        data[field.get("name")] = CONTACT_INPUT[key]
    return form.get("action"), data


def submit_contact(client):
    from django.apps import apps

    FormSubmission = apps.get_model("wagtailforms", "FormSubmission")
    soup = soup_of(client.get("/contact-us/"))
    action, data = _contact_post_data(soup)
    before = FormSubmission.objects.count()
    mail.outbox = []
    r = client.post(action, data)
    return {
        "response": r,
        "labels_sent": sorted(data.keys()),
        "before": before,
        "after": FormSubmission.objects.count(),
        "mails": list(mail.outbox),
    }


def observe_contact_thanks(client):
    s = submit_contact(client)
    return {"status": s["response"].status_code,
            "texts": visible_texts(main_content(soup_of(s["response"])))}


def observe_contact_saved(client):
    s = submit_contact(client)
    return {"before": s["before"], "after": s["after"]}


def observe_contact_mail(client):
    s = submit_contact(client)
    return {"mails": [{"subject": m.subject, "from": m.from_email, "to": list(m.to)} for m in s["mails"]]}


def observe_api(client):
    out = {}
    for url in ["/api/v2/pages/", "/api/v2/pages/?offset=20"]:
        r = client.get(url)
        out[url] = {"status": r.status_code, "json": json.loads(r.content)}
    return out


def observe_data(client):
    from django.apps import apps

    Page = apps.get_model("wagtailcore", "Page")
    Image = apps.get_model("wagtailimages", "Image")
    pages = {}
    for p in Page.objects.filter(depth__gt=1).order_by("path"):
        url = p.url_path.replace("/home", "", 1) or "/"
        r = client.get(url)
        soup = soup_of(r) if r.status_code == 200 else None
        pages[url] = {
            "status": r.status_code,
            "title": p.title,
            "images_shown": len(soup.find_all("img")) if soup else None,
        }
    return {"page_count": Page.objects.count(), "image_count": Image.objects.count(), "pages": pages}


OBSERVERS = {
    "menu": observe_menu,
    "blog": observe_blog,
    "breads": observe_breads,
    "location_hours": observe_location_hours,
    "location_status": observe_location_status,
    "search": observe_search,
    "contact_thanks": observe_contact_thanks,
    "contact_saved": observe_contact_saved,
    "contact_mail": observe_contact_mail,
    "api": observe_api,
    "data": observe_data,
}


# ---------------------------------------------------------------- 기대값

def expected(name):
    path = expected_dir() / f"{name}.json"
    if not path.exists():
        raise AssertionError(f"기대값 파일이 없다: {path} — 원본에서 tests/capture_expected.py로 담아야 한다")
    return json.loads(path.read_text(encoding="utf-8"))["observed"]


def normalize(value):
    """json으로 한 번 오간 모양으로 맞춘다(튜플 → 리스트 등)."""
    return json.loads(json.dumps(value, ensure_ascii=False))
