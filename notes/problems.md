# 문제 기록 (초안)

출처: notes/gap.md. 기준: notes/request.md · notes/keep.md.
gap.md에서 「막음」인 줄과, keep.md의 기능을 깨뜨릴 수 있는 「위험」인 줄만 올렸다. 나머지는 맨 아래 「올리지 않은 줄」에 있다.
「추측」이라고 적은 것은 직접 확인하지 못한 것이다.

**올린 문제: P-01 ~ P-08, P-11 ~ P-13** (2026-12-08에 고름). P-09(django-debug-toolbar)는 P-02에 묶었다. P-10은 아래 「이번에 올리지 않은 문제」에 남겼다.

**올리는 방식:** 목표 판(Wagtail 8.1 · Django 6 · Python 3.12)으로 한 번에 올린다. 중간 판은 거치지 않는다 (CLAUDE.md 「공통 규칙」, 2026-12-08에 정함). 공식 문서는 단계별을 권하지만 이 저장소는 따르지 않기로 했다. 그래서 생기는 위험은 P-08에 모았다.

---

## P-01 Python 판 (3.10 → 3.12)
- **종류:** 막음
- **근거:** venv는 Python 3.10.22이고, `runtime.txt:1`은 `python-3.10.2`다. Wagtail 8.1은 3.11 ~ 3.15, Django 6.0은 3.12 이상을 요구한다. Wagtail 2.16은 3.10까지만 지원한다 (upgrading.html 표, Django 6.0 릴리스 노트). Pillow 9.5.0에 3.12용 휠이 없다는 것은 추측이다.
- **완료 상태:** venv와 `runtime.txt`가 Python 3.12이고, 그 위에서 `manage.py check`가 오류 없이 끝난다.
- **확인 방법:** `.\.venv\Scripts\python.exe --version`, `py -3.12 ..\setup\kituv.py pip list -p .venv`로 pillow 판을 본다. `.\.venv\Scripts\python.exe manage.py check`를 돌린다.
- **얽힘:** P-02와 함께 풀어야 한다. Wagtail 2.16은 3.11 이상에서 돌지 않고, Wagtail 8.1은 3.10에서 돌지 않는다. 그래서 Python 3.12 venv를 새로 만들고, 거기에 Wagtail 8.1과 Django 6을 바로 설치한다. P-10(운영 의존성)과도 얽혀 있다.

## P-02 Django · Wagtail · django-debug-toolbar 고정 범위 (P-09를 묶음)
- **종류:** 막음
- **근거:** `requirements/base.txt:1`은 `Django>=4.0,<4.1`, `:3`은 `wagtail>=2.16,<2.17`이다. 설치된 wagtail 2.16.3은 `Django (<4.1,>=3.2)`를 요구한다(`wagtail-2.16.3.dist-info/METADATA:27`). Wagtail 8.1은 Django 5.2 · 6.0 · 6.1을 요구한다. 공식 문서는 「기능 릴리스 하나씩, Django · Python은 따로」 올리라고 하지만(upgrading.html), 이 저장소는 한 번에 올린다(문서 머리 「올리는 방식」).
  - django-debug-toolbar (P-09에서 옮김): `requirements/base.txt:5`는 `>=3.2,<4`이고 설치판은 3.8.1이다. 최신 9.0.0은 Django 5.2 이상을 요구한다 (PyPI). `bakerydemo/urls.py:5`, `:24`는 DEBUG와 상관없이 import하고, `settings/base.py:66`, `:78`에도 등록되어 있다. 3.x가 Django 6에서 돌지 않는다는 것은 추측이다.
- **완료 상태:** `requirements/base.txt`의 범위가 Wagtail 8.1.x, Django 6.0.x, 그리고 Django 6을 지원하는 django-debug-toolbar를 가리키고, venv에 그 판들이 설치되어 있다. `manage.py check`가 통과하고 개발 서버의 모든 화면이 뜬다.
- **확인 방법:** `pip list`로 wagtail · django · django-debug-toolbar 판을 본다. `manage.py check`와 `manage.py makemigrations --check --dry-run`을 돌린다. 개발 서버로 홈을 연다.
- **얽힘:** P-01, P-03, P-04, P-05, P-06, P-07, P-08과 함께 풀어야 한다. 한 번에 올리므로, 이 문제들이 모두 풀려야 새 판에서 앱이 뜬다.

## P-03 `wagtail.core` 모듈 경로 (코드 · 설정 · 마이그레이션)
- **종류:** 막음
- **근거:** 앱 코드의 import는 다음과 같다. `bakerydemo/urls.py:9`, `search/views.py:5`, `base/models.py:16`, `:17`, `blog/models.py:14`, `:15`, `breads/models.py:10`, `:11`, `locations/models.py:9`, `:11`, `base/blocks.py:3`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`. 설정은 `settings/base.py:60`(`'wagtail.core'`)이다. 마이그레이션 16개 파일이 `wagtail.core.fields`와 `wagtail.core.blocks`를 참조한다(예: `base/migrations/0001_initial.py:58`). 이 경로는 3.0에서 이름이 바뀌었고 5.0에서 지워졌다.
- **완료 상태:** `grep -rn "wagtail.core" bakerydemo`(마이그레이션 포함)에서 결과가 0건이고, 빈 DB와 기존 DB 모두에서 `migrate`가 성공한다.
- **확인 방법:** 위의 grep을 돌린다. 기존 DB 사본에 `manage.py migrate`를 돌린다. 새 파일에 `manage.py migrate`와 `load_initial_data`를 돌린다.
- **얽힘:** P-02와 P-08(마이그레이션 변경)과 함께 풀어야 한다. 한 번에 올리므로 옛 경로를 거쳐 갈 중간 판이 없다. 마이그레이션 파일의 경로도 이번에 같이 바꿔야 한다.

## P-04 편집 패널 import (`edit_handlers`, `*ChooserPanel`, `StreamFieldPanel`)
- **종류:** 막음 (모델 파일 import가 실패하면 모든 화면이 깨진다)
- **근거:** `base/models.py:8`, `:14`, `:19`, `blog/models.py:13`, `:16`, `:18`, `breads/models.py:7`, `:8`, `:14`, `locations/models.py:10`, `:13`. 3.0에서 `wagtail.admin.panels`와 `FieldPanel`로 바뀌었고, 5.0에서 지워졌다.
- **완료 상태:** `edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`이 grep에서 0건이다. 관리자 편집 화면이 모든 페이지 유형에서 열린다.
- **확인 방법:** grep을 돌린다. `/admin/`에서 홈, 블로그 글, 빵, 매장, 문의 페이지의 편집 화면을 하나씩 연다.
- **얽힘:** P-02, P-03과 함께 풀어야 한다.

## P-05 `wagtail.contrib.modeladmin` 제거
- **종류:** 막음
- **근거:** `base/wagtail_hooks.py:1`, `:2`, `:71`, `:72`, `settings/base.py:57`. 5.0에서 폐기 예고되고 6.0에서 지워졌다. 대체 패키지 wagtail-modeladmin이 지원하는 판은 확인하지 못했다 (PyPI 페이지가 열리지 않음).
- **완료 상태:** Wagtail 8.1에서 앱을 불러올 때 오류가 없다. 관리자 메뉴의 Bread Categories와 Bakery Misc(빵 재료 · 종류 · 원산지, People, Footer Text)를 지금처럼 관리할 수 있다.
- **확인 방법:** `manage.py check`를 돌린다. `/admin/`에서 두 메뉴 그룹을 열고 목록, 검색, 수정을 해 본다.
- **얽힘:** P-06과 얽혀 있다. 이 파일의 메뉴 아이콘이 `fa-*`다(`:43`, `:51`, `:64`).

## P-06 wagtailfontawesome (패키지 · `<head>` 템플릿 · 프런트 아이콘)
- **종류:** 막음
- **근거:** 패키지 코드는 `.venv/Lib/site-packages/wagtailfontawesome/wagtail_hooks.py:11`에서 `from wagtail.core import hooks`를 쓰고, 대체 경로도 없어서 5.0 이후 ImportError가 난다. `:2`의 `pkg_resources`는 서버 로그에 제거 예정 경고로 나온다. 패키지 고정 범위는 `requirements/base.txt:4`다. 모든 화면의 `templates/includes/head.html:30`, `:31`이 이 패키지의 템플릿 태그를 쓴다. 푸터 아이콘(`templates/includes/footer.html:9` ~ `:27`)과 빵 부스러기의 홈 아이콘(`templates/tags/breadcrumbs.html:11`)이 이 패키지의 CSS에 기댄다.
- **완료 상태:** 새 판에서 모든 화면이 오류 없이 뜨고, 푸터 아이콘 3개와 빵 부스러기의 홈 아이콘이 지금처럼 보인다.
- **확인 방법:** 홈, 블로그 글, 빵, 매장 상세 화면을 열어 빵 부스러기 맨 앞의 집 아이콘을 누르면 홈으로 가는지 본다. 푸터 아이콘이 보이는지 본다. 서버 로그에 `pkg_resources` 경고가 없는지 본다.
- **얽힘:** P-05와 얽혀 있다 (관리자 아이콘이 `fa-*`).
- **체크리스트:** 메뉴 (빵 부스러기의 홈 링크), 그리고 기동이 안 되면 전부.

## P-07 검색: `Query` 이동과 검색 설정
- **종류:** 막음 (`Query`). 위험 (`INDEX`, 추측)
- **근거:** `search/views.py:6`, `:38`, `:41`. 5.0에서 `wagtail.contrib.search_promotions`로 옮겨졌다. `bakerydemo/urls.py:11`이 검색 뷰를 import하므로 실패하면 사이트 전체가 뜨지 않는다. `settings/base.py:182`의 `'INDEX'`는 8.0에서 `INDEX_PREFIX`로 바뀌었다. 기존 검색어 3행이 새 위치로 따라오는지는 추측이다.
- **완료 상태:** `/search/?q=bread`처럼 글, 빵, 매장이 섞여 나오는 검색에서 지금과 같은 결과가 나온다. 검색할 때마다 검색어 기록의 조회 수가 오른다.
- **확인 방법:** 올리기 전에 `/search/?q=bread`, `/search/?q=reykjavik`, `/search/?q=`의 결과 목록을 저장해 두고, 올린 뒤 비교한다. 관리자 화면의 검색어 통계(Promoted search results 쪽)에서 기록이 남는지 본다.
- **얽힘:** P-02, P-03과 함께 풀어야 한다. 검색어 기록은 P-08(기존 DB 마이그레이션)과도 얽혀 있다.
- **체크리스트:** 검색.

## P-08 StreamField 저장 형식과 기존 DB의 한 번에 마이그레이션 (데이터)
- **종류:** 위험
- **근거:** 본문 필드는 `base/models.py:124`, `:174`, `:306`, `:350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`에 있다. 지금 DB의 본문은 text 열에 JSON 문자열로 들어 있다(SQLite `typeof`로 확인). 3.0부터 `use_json_field`를 요구하고, 5.0 이후에는 JSON 열을 쓴다. DB(`settings/base.py:116` ~ `:120`)에는 페이지 31개, 이미지 37개가 있다.
  - 한 번에 올리기: 2.16 DB(`wagtailcore` 마지막 적용 `0001_squashed_0016_change_page_url_path_to_text_field`, `django_migrations`로 확인)를 8.1로 바로 `migrate`해야 한다. 8.1 패키지 안에 2.16 이후의 Wagtail 마이그레이션이 모두 남아 있어 바로 `migrate`할 수 있는지는 추측이다. StreamField 열 전환과 `Query`의 `search_promotions` 이동(P-07)이 이 한 번의 `migrate`에 들어간다.
- **완료 상태:** 기존 DB 사본에 8.1 판으로 바로 `migrate`가 성공한다. 올린 뒤 페이지와 이미지 수가 같고, 모든 페이지의 본문 블록(제목, 문단, 이미지, 인용, 임베드)이 올리기 전과 같게 보인다. `makemigrations --check`가 바뀐 것이 없다고 답한다.
- **확인 방법:** 작업은 DB 사본으로 한다. 첫 단계에서 사본에 `manage.py migrate`를 시험한다. 실패하면 멈추고, 데이터 마이그레이션만 중간 판으로 돌릴지 사람이 다시 정한다. 올리기 전과 후에 `manage.py shell`에서 `Page.objects.count()`와 `Image.objects.count()`를 비교한다. 본문이 있는 페이지 몇 개(홈, About, 블로그 글 하나, 빵 하나, 매장 하나)를 화면으로 비교한다.
- **얽힘:** P-02, P-03, P-07과 함께 풀어야 한다.
- **체크리스트:** 데이터, 그리고 모든 화면의 본문.

## P-11 문의: 감사 화면 · 저장 · 메일
- **종류:** 위험 (추측)
- **근거:** `base/models.py:330`, `:342`(`AbstractEmailForm`), `templates/base/form_page.html:38`, `:40`, `templates/base/form_page_landing.html:10`, `settings/dev.py:5`(콘솔 메일). 8.0에서 폼 제출 목록 쪽이 바뀌었고, Django 5.0에서 폼 렌더링이 바뀌었다. 기존 제출 1행이 그대로 남는지는 추측이다.
- **완료 상태:** 문의를 보내면 감사 화면이 뜬다. 관리자 화면의 Forms에 새 제출과 기존 제출이 모두 보인다. 개발 서버 콘솔에 보내는 주소, 받는 주소, 제목이 맞는 메일이 찍힌다. 필수 항목을 비우면 오류가 보인다.
- **확인 방법:** 개발 서버에서 Contact 페이지로 문의를 보낸다. `/admin/forms/`에서 제출 목록을 본다. runserver 콘솔 출력에서 메일을 확인한다.
- **얽힘:** 없음 (올린 뒤 확인)
- **체크리스트:** 문의, 문의 저장, 문의 메일.

## P-12 외부 연동 API 응답
- **종류:** 위험 (추측)
- **근거:** `bakerydemo/api.py:13` ~ `:15`. 8.1에서도 v2는 남아 있다(8.2에서 폐기 경고, 9.0에서 제거 예정). 2.16과 8.1 사이에 응답 항목이 바뀌었는지는 확인하지 못했다.
- **완료 상태:** `/api/v2/pages/`, `/api/v2/pages/<id>/`, `/api/v2/pages/?type=blog.BlogPage&fields=*`의 항목 이름과 값이 올리기 전과 같다.
- **확인 방법:** 올리기 전에 위 URL들의 JSON을 파일로 저장해 두고, 올린 뒤 diff로 비교한다.
- **얽힘:** 없음.
- **체크리스트:** 외부 연동 API.

## P-13 블로그 태그 경로와 메뉴 루트 (낮은 판의 API에 기대는 곳)
- **종류:** 위험 (추측)
- **근거:** `blog/models.py:181` ~ `:191`(`@route`. 4.0부터 `re_path`로 이어진다), `base/templatetags/navigation_tags.py:17`(`Site.find_for_request`. 읽은 릴리스 노트에는 언급이 없다). 두 곳 모두 django-modelcluster · taggit 판이 바뀌는 것과 맞물린다 (`django_modelcluster-5.3.dist-info/METADATA:26`이 pytz를 요구하는데, pytz는 Django 5.0에서 지원이 지워졌다).
- **완료 상태:** 위 메뉴와 드롭다운이 지금과 같다. 블로그 목록 순서가 같다. 태그를 누르면 그 태그의 글만 남는다. 없는 태그 주소로 가면 안내와 함께 목록으로 돌아간다.
- **확인 방법:** 홈에서 위 메뉴를 모두 눌러 본다. 블로그 목록에서 태그를 하나 누른다. `/blog/tags/없는태그/`를 연다.
- **얽힘:** P-02와 함께 확인한다.
- **체크리스트:** 메뉴, 블로그.

---

# 이번에 올리지 않은 문제 (P-10)
이번에는 고르지 않았다. 나중에 다시 고를 수 있게 내용은 그대로 둔다. 운영 환경에만 해당한다.

## P-10 운영 의존성과 운영 설정 (Elasticsearch 5 · 저장소 설정)
- **종류:** 막음 (추측). 운영 환경에만 해당한다.
- **근거:** `requirements.txt:1`이 `production.txt`를 포함한다. `requirements/production.txt:2`(elasticsearch 5.5.3), `:4` ~ `:15`(dj-database-url 0.4.1, uwsgi, psycopg2<3, whitenoise 5.0, boto3 1.9, django-storages 1.8, botocore<1.13 등)이 Python 3.12와 Django 6에 맞는다는 근거가 없다 (추측). `settings/production.py:54`의 `elasticsearch5` 백엔드는 6.0에서 지워졌다. `settings/production.py:92`, `:101`, `:110`의 `STATICFILES_STORAGE`와 `DEFAULT_FILE_STORAGE`는 Django 5.1에서 지워졌다.
- **완료 상태:** `pip install -r requirements.txt`가 Python 3.12에서 성공한다. 운영 설정에서 `manage.py check --deploy`가 저장소와 검색 백엔드 오류 없이 통과한다.
- **확인 방법:** 별도 venv에서 설치를 시험한다. `DJANGO_SETTINGS_MODULE=bakerydemo.settings.production`으로 `manage.py check`를 돌린다. 운영에서 이미지 URL이 열리는지 본다.
- **얽힘:** P-01, P-02와 얽혀 있다.
- **체크리스트:** 검색(운영), 데이터(이미지, 운영).

---

## 올리지 않은 줄 (gap.md에서 뺀 것)
| gap.md의 줄 | 뺀 이유 |
|---|---|
| 패키지 · django-dotenv | 막는다는 근거가 없고, 체크리스트 기능과 상관이 없다 (추측으로 낮음). |
| 패키지 · Pillow | 따로 두지 않고 P-01(Python 3.12)에 묶었다. |
| 패키지 · django-modelcluster · pytz | 따로 두지 않고 P-13에 묶었다. Wagtail이 올라가면 같이 올라간다 (추측). |
| 코드 · Elasticsearch 5 백엔드, 저장소 설정 | 따로 두지 않고 P-10에 묶었다. |
| 코드 · `USE_L10N` | 지역화는 이미 켜져 있어 동작이 같고, 막지도 않는다 (추측). |
| 코드 · `DEFAULT_AUTO_FIELD` | `AutoField`로 명시해 두어 Django 6의 기본값 변경에 영향을 받지 않는다. |
| 코드 · `serve_preview` | 관리자 미리보기만 해당해 체크리스트 밖이다. |
| 코드 · 영업 중 판단 | 판을 올려도 동작을 바꾸는 항목을 찾지 못했다. 체크리스트에 있으니 올린 뒤 매장 화면은 확인하는 것이 좋다. |
| 코드 · 사이트맵 다국어 | 체크리스트 밖이다. |
| 템플릿 · 문의 폼 필드 렌더링 | 따로 두지 않고 P-11에 묶었다. |
| 템플릿 · 영업시간 표기 | 지역화가 이미 켜져 있어 표기가 같다고 본다 (추측). 위험이 낮다. |
| 프런트 · ☰ 메뉴, jQuery · Bootstrap 3 | 정적 파일로 직접 들고 있어 판 올리기와 상관이 없다. |
| 프런트 · 관리자 `fa-*` 아이콘 | 관리자 화면의 아이콘만 빠지고, 체크리스트 밖이다. 고칠 때는 P-05 · P-06과 같이 손대게 된다. |
| 프런트 · Google 지도 | 판 올리기와 상관이 없다. |
| 데이터 · 검색어 기록 `Query` 3행 | 따로 두지 않고 P-07에 묶었다. |
| 데이터 · 문의 제출 기록 1행 | 따로 두지 않고 P-11에 묶었다. |
| 데이터 · 이미지 파일과 렌디션 | 원본이 JPG라 8.0의 형식 변환 변경과 상관이 없다. 이미지 수 확인은 P-08에 들어 있다. |
