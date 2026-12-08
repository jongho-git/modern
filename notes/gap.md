# 차이 분석 — Wagtail 2.16 → 8.1 · Django 4.0 → 6 · Python 3.10 → 3.12

기준: notes/request.md · notes/keep.md. 코드와 설치 패키지는 고치거나 설치하지 않고 읽기만 했다.

## 지금 설치된 판 (py -3.12 ..\setup\kituv.py pip list -p .venv, 2026-12-08)
Python 3.10.22 · Django 4.0.10 · wagtail 2.16.3 · django-debug-toolbar 3.8.1 · django-dotenv 1.4.1 · wagtailfontawesome 1.1.4 · pillow 9.5.0 · django-modelcluster 5.3 · django-taggit 2.1.0 · setuptools 81.0.0

## 공식 문서에서 확인한 것
- Wagtail 8.1이 지원하는 판: Django 5.2 · 6.0 · 6.1, Python 3.11 ~ 3.15. Wagtail 2.16이 지원하는 판: Django 3.2 · 4.0, Python 3.7 ~ 3.10. 출처: docs.wagtail.org/en/stable/releases/upgrading.html
- 올리는 방법: 「한 번에 기능 릴리스 하나씩」 올리고, Django · Python은 따로 올리라고 권한다. 거쳐 갈 LTS는 4.1, 5.2, 6.3, 7.0, 7.4다. Django 6.0을 지원하는 첫 판은 Wagtail 7.2다. 출처는 위와 같다.
- Django 6.0은 Python 3.12 · 3.13 · 3.14를 지원한다. 출처: docs.djangoproject.com/en/6.0/releases/6.0/
- 위 내용은 공식 페이지를 읽게 한 하위 에이전트의 보고에서 옮겼다. wagtail-modeladmin의 PyPI 페이지는 봇 차단으로 열리지 않아 지원 판을 확인하지 못했다.

## 표
막음 = 이대로는 설치나 기동이 안 된다. 위험 = 올라가도 기능이 달라지거나 깨질 수 있다. 낮음 = 영향이 거의 없다고 본다.

| 구분 | 항목 | 지금 | 요구 / 바뀐 점 | 판정 | 체크리스트 영향 | 근거 |
|---|---|---|---|---|---|---|
| 패키지 | Python | venv 3.10.22, runtime.txt `python-3.10.2` | Wagtail 8.1은 3.11 ~ 3.15, Django 6.0은 3.12 이상을 요구한다. 반대로 Wagtail 2.16은 3.10까지만 지원한다 | 막음 | 전부 | `runtime.txt:1`, pip list, upgrading.html 표, Django 6.0 릴리스 노트 |
| 패키지 | Django 고정 범위 | `Django>=4.0,<4.1` | Wagtail 8.1은 Django 5.2 · 6.0 · 6.1을 요구한다. 설치된 wagtail 2.16.3의 메타데이터는 `Django (<4.1,>=3.2)`다 | 막음 | 전부 | `requirements/base.txt:1`, `.venv/Lib/site-packages/wagtail-2.16.3.dist-info/METADATA:27` |
| 패키지 | Wagtail 고정 범위 | `wagtail>=2.16,<2.17` | 8.1이 목표다. 기능 릴리스 하나씩, LTS 4.1 → 5.2 → 6.3 → 7.0/7.4를 거치라고 권한다 | 막음 | 전부 | `requirements/base.txt:3`, upgrading.html |
| 패키지 | wagtailfontawesome | `>=1.1.3,<1.2`, 설치판 1.1.4. 최신판 1.2.1(2020)도 Wagtail 2 이전 예제를 쓴다 | 패키지 코드가 `from wagtail.core import hooks`를 쓰는데, 이 모듈은 Wagtail 5.0에서 지워졌다. 대체 경로 `wagtail.wagtailcore`도 없어서 앱을 불러올 때 ImportError가 난다. `pkg_resources`도 import하는데, 지금 서버 로그에 「2025-11-30 이후 제거 예정」 경고가 찍힌다 | 막음 | 전부 (앱을 불러오지 못함). 프런트 아이콘은 아래 템플릿 줄 참고 | `requirements/base.txt:4`, `.venv/Lib/site-packages/wagtailfontawesome/wagtail_hooks.py:2`, `:11`, 서버 기동 로그 |
| 패키지 | django-debug-toolbar | `>=3.2,<4`, 설치판 3.8.1 | 최신 9.0.0은 Django 5.2 이상을 요구한다. 고정 범위가 3.x라서 Django 6과 맞는 판을 고를 수 없다. 3.x가 Django 6을 지원하지 않는다는 것은 추측 | 막음 | 전부 (`urls.py`가 무조건 import함) | `requirements/base.txt:5`, `bakerydemo/urls.py:5`, `:24`, `settings/base.py:66`, `:78`, PyPI django-debug-toolbar |
| 패키지 | django-dotenv | 1.4.1, 마지막 배포는 1.4.2(2017) | 지원하는 Django 판이 적혀 있지 않다. Python 3.12와 Django 6에서 그대로 돌아간다는 것은 추측 | 낮음 (추측) | 없음 | `requirements/base.txt:2`, `manage.py:5`, `:9`, `bakerydemo/wsgi.py:12`, `:16`, PyPI |
| 패키지 | Pillow | 9.5.0 | Python 3.12용 바이너리 휠이 없어서 10.x 이상이 필요하다는 것은 추측. 버전은 Wagtail 쪽 의존성이 정한다 | 막음 (추측) | 데이터(이미지) | pip list |
| 패키지 | django-modelcluster · pytz | modelcluster 5.3이 `pytz`를 요구한다 | Django 5.0에서 pytz 지원이 지워졌다. Wagtail이 올라가면 새 modelcluster가 같이 들어온다는 것은 추측 | 위험 (추측) | 블로그(저자, 태그), 매장(영업시간) | `.venv/Lib/site-packages/django_modelcluster-5.3.dist-info/METADATA:26`, Django 5.0 릴리스 노트 |
| 패키지 | 운영 의존성 | `requirements.txt`가 `production.txt`를 포함한다. elasticsearch 5.5.3, psycopg2<3, whitenoise 5.0, django-storages 1.8, boto3 1.9.189, botocore<1.13, dj-database-url 0.4.1, uwsgi<2.1 | 모두 2017~2019년 무렵의 판이다. Python 3.12와 Django 6에서 설치되거나 동작한다는 근거가 없다 (추측) | 막음 (추측) | 검색(운영), 데이터(이미지, 운영) | `requirements.txt:1`, `requirements/production.txt:2`, `:4` ~ `:15` |
| 코드 | `wagtail.core` 모듈 경로 | 앱 코드 9곳 | 3.0에서 `wagtail`로 이름이 바뀌었고, 5.0에서 옛 경로가 지워졌다 | 막음 | 전부 | `bakerydemo/urls.py:9`, `search/views.py:5`, `base/models.py:16`, `:17`, `blog/models.py:14`, `:15`, `breads/models.py:10`, `:11`, `locations/models.py:9`, `:11`, `base/blocks.py:3`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8` |
| 코드 | `INSTALLED_APPS`의 `'wagtail.core'` | 있음 | 3.0부터 `'wagtail'`이다 | 막음 | 전부 | `bakerydemo/settings/base.py:60` |
| 코드 | 편집 패널 import | `wagtail.admin.edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel` | 3.0에서 `wagtail.admin.panels`와 `FieldPanel`로 바뀌었고, 5.0에서 지워졌다. 모델 파일 import가 실패하므로 화면도 같이 깨진다 | 막음 | 전부 | `base/models.py:8`, `:14`, `:19`, `blog/models.py:13`, `:16`, `:18`, `breads/models.py:7`, `:8`, `:14`, `locations/models.py:10`, `:13` |
| 코드 | `wagtail.contrib.modeladmin` | 관리자 메뉴 그룹 2개 | 5.0에서 폐기 예고되고 6.0에서 지워졌다. 대체는 외부 패키지 wagtail-modeladmin인데 지원 판은 확인하지 못했다 | 막음 | 직접 영향 없음 (관리자 화면). 앱을 불러오지 못하면 전부 | `base/wagtail_hooks.py:1`, `:2`, `:71`, `:72`, `settings/base.py:57`, Wagtail 5.0 · 6.0 릴리스 노트 |
| 코드 | 검색어 통계 `Query` | `from wagtail.search.models import Query` | 5.0에서 `wagtail.contrib.search_promotions`로 옮겨졌다. `urls.py`가 검색 뷰를 import하므로, import가 실패하면 사이트 전체가 뜨지 않는다 | 막음 | 검색 (그리고 전부) | `search/views.py:6`, `:38`, `:41`, `bakerydemo/urls.py:11`, `settings/base.py:44`, Wagtail 5.0 릴리스 노트 |
| 코드 | 검색 백엔드 `INDEX` 옵션 | `'INDEX': 'bakerydemo'` | 8.0에서 `INDEX_PREFIX`로 바뀌었다. database 백엔드에서 무시되는지 오류가 나는지는 추측 | 위험 (추측) | 검색 | `settings/base.py:182`, Wagtail 8.0 릴리스 노트 |
| 코드 | Elasticsearch 5 백엔드 | 운영에서 환경 변수가 있을 때 `elasticsearch5`를 쓴다 | 6.0에서 Elasticsearch 5와 6 백엔드가 지워졌다 | 막음 (운영) | 검색(운영) | `settings/production.py:51`, `:54`, Wagtail 6.0 릴리스 노트 |
| 코드 | 저장소 설정 | `STATICFILES_STORAGE`, `DEFAULT_FILE_STORAGE` | Django 5.1에서 두 설정이 지워졌고 `STORAGES`를 써야 한다. 그대로 두면 운영의 정적 파일 manifest와 S3/GCS 미디어 설정이 적용되지 않는다는 것은 추측 | 위험 (운영) | 데이터(이미지 표시, 운영) | `settings/production.py:92`, `:101`, `:110`, Django 5.1 릴리스 노트 |
| 코드 | `USE_L10N` | `True` | Django 5.0에서 설정이 지워졌다. 지역화는 늘 켜진 상태가 되어 지금(True)과 같다. 그대로 두면 무시된다는 것은 추측 | 낮음 | 매장(영업시간 표기) 같음 | `settings/base.py:152` |
| 코드 | `DEFAULT_AUTO_FIELD` | `AutoField`로 명시 | Django 6.0에서 기본값이 BigAutoField로 바뀌었다. 명시해 두었으므로 앱 모델은 영향이 없다 | 낮음 | 없음 | `settings/base.py:91`, Django 6.0 릴리스 노트 |
| 코드 | 블로그 태그 경로 `@route` | `RoutablePageMixin`과 정규식 `@route` | 4.0에서 `path`와 `re_path`가 생겼고 `route`는 `re_path`로 이어진다. 그대로 동작한다는 것은 추측 | 위험 (추측) | 블로그(태그 필터) | `blog/models.py:181` ~ `:191`, Wagtail 4.0 릴리스 노트 |
| 코드 | `serve_preview(self, request, mode_name)` | 직접 덮어씀 | 4.0에서 미리보기가 `PreviewableMixin`으로 분리되었다. 관리자 미리보기만 해당한다 | 낮음 | 없음 | `blog/models.py:200`, Wagtail 4.0 릴리스 노트 |
| 코드 | `Site.find_for_request` | 메뉴 루트를 구한다 | 읽은 릴리스 노트에는 언급이 없다. 그대로 있다는 것은 추측 | 위험 (추측) | 메뉴 | `base/templatetags/navigation_tags.py:17` |
| 코드 | 문의 폼 `AbstractEmailForm` | 저장과 메일 발송을 Wagtail 기본 동작에 맡긴다 | 8.0에서 `submissions_list_view_class`가 바뀌었다(이 코드는 쓰지 않음). 저장과 메일 동작이 그대로라는 것은 추측 | 위험 (추측) | 문의, 문의 저장, 문의 메일 | `base/models.py:330`, `:342`, `settings/dev.py:5`, Wagtail 8.0 릴리스 노트 |
| 코드 | 영업 중 판단 | `datetime.now()` (naive), `USE_TZ=True`, `TIME_ZONE='UTC'` | Django와 Wagtail 릴리스 노트에서 이 동작을 바꾸는 항목은 찾지 못했다. 서버 시각을 그대로 쓰는 방식은 판이 올라가도 같다는 것은 추측 | 낮음 (추측) | 매장 영업 중 판단 | `locations/models.py:185` ~ `:186`, `settings/base.py:148`, `:154` |
| 코드 | API v2 | pages · images · documents 엔드포인트 | 8.1에서도 v2는 남아 있다(8.2에서 폐기 경고, 9.0에서 제거 예정). 2.16에서 8.1 사이에 응답 항목이 바뀌었는지는 확인하지 못했다 (추측) | 위험 (추측) | 외부 연동 API | `bakerydemo/api.py:13` ~ `:15`, Wagtail 8.1 릴리스 노트 |
| 코드 | 사이트맵 | 다국어 켜짐 | 8.1부터 다국어 사이트맵이 모든 로케일 페이지를 담는다 | 낮음 | 없음 | `settings/base.py:189`, `bakerydemo/urls.py:22`, Wagtail 8.1 릴리스 노트 |
| 템플릿 | `{% load wagtailfontawesome %}{% fontawesome_css %}` | 모든 화면의 `<head>`에 있다 | 패키지를 빼면 모든 화면에서 TemplateSyntaxError가 난다. 그대로 두면 위의 패키지 문제로 기동되지 않는다 | 막음 | 전부 | `templates/includes/head.html:30`, `:31` |
| 템플릿 | Font Awesome 아이콘 클래스 | 푸터의 SNS 아이콘, 빵 부스러기의 홈 아이콘 | wagtailfontawesome이 주는 `fontawesome.css`에 기대고 있다. CSS가 빠지면 아이콘이 사라진다 | 위험 | 메뉴(빵 부스러기 홈 링크가 보이지 않을 수 있음) | `templates/includes/footer.html:9` ~ `:27`, `templates/tags/breadcrumbs.html:11` |
| 템플릿 | 문의 폼 필드 렌더링 | `{{ field.label_tag }}`와 `{{ field }}`를 직접 그린다 | Django 5.0에서 폼 기본 렌더링이 div 방식으로 바뀌었다. 필드를 하나씩 그리므로 영향이 작다는 것은 추측 | 낮음 (추측) | 문의 | `templates/base/form_page.html:38`, `:40`, Django 5.0 릴리스 노트 |
| 템플릿 | 영업시간 표기 | `{{ hours.opening_time }}`가 지역화된 시각을 그린다 | 지역화는 이미 켜져 있어서 바뀌지 않는다는 것은 추측 | 낮음 (추측) | 매장 | `templates/locations/location_page.html:52`, `:55` |
| 프런트 | ☰ 메뉴와 jQuery · Bootstrap 3 | 정적 파일로 직접 들고 있다 | Wagtail이나 Django를 올려도 바뀌지 않는다 | 낮음 | 메뉴(☰) 영향 없음 | `templates/includes/header.html:8`, `:23`, `templates/base.html:42`, `:43` |
| 프런트 | 관리자 아이콘 `fa-*` | 블록 아이콘과 메뉴 아이콘 | 6.0에서 아이콘 폰트가 지워지고 SVG 아이콘으로 바뀌었다. 관리자 화면에서 아이콘만 빠진다 | 낮음 | 없음 (관리자 화면) | `base/blocks.py:48`, `:59`, `:66`, `base/wagtail_hooks.py:43`, `:51`, `:64`, Wagtail 6.0 릴리스 노트 |
| 프런트 | Google 지도 | 외부 스크립트, 키가 코드에 박혀 있다 | 판 올리기와는 상관없다 | 낮음 | 매장(지도) 영향 없음 | `templates/locations/location_page.html:109`, `settings/base.py:176` |
| 데이터 | DB | SQLite `bakerydemodb`. 페이지 31, 이미지 37, 문의 제출 1, 검색어 3 (manage.py shell로 확인) | 기능 릴리스마다 마이그레이션을 차례로 돌려야 한다 | 위험 | 데이터 | `settings/base.py:116` ~ `:120`, upgrading.html |
| 데이터 | 앱 마이그레이션의 `wagtail.core` 참조 | 16개 파일 | 옛 마이그레이션이 `wagtail.core.fields`와 `wagtail.core.blocks`를 import한다. 5.0 이후 `migrate`가 실패한다 | 막음 | 데이터 (그리고 전부) | `base/migrations/0001_initial.py:58` 외. `grep -rl wagtail.core bakerydemo/*/migrations` 결과 16개 |
| 데이터 | StreamField 저장 형식 | 본문이 text 열에 JSON 문자열로 들어 있다 (`typeof`로 확인) | 3.0부터 `use_json_field`를 요구하고, 5.0 이후에는 JSON 열을 쓴다. 열을 바꾸는 마이그레이션이 필요하다 | 위험 | 데이터, 모든 화면의 본문 | `base/models.py:124`, `:174`, `:306`, `:350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`, Wagtail 3.0 · 5.0 · 6.0 릴리스 노트 |
| 데이터 | 검색어 기록 `Query` | 3행 | 모델이 `search_promotions`로 옮겨졌다. 기존 행이 따라오는지는 추측 | 위험 (추측) | 없음 (검색 결과와는 무관) | `search/views.py:6`, `settings/base.py:44`, Wagtail 5.0 릴리스 노트 |
| 데이터 | 문의 제출 기록 | 1행 | 판을 올리는 동안 제출 데이터 형식이 바뀌는지는 확인하지 못했다 (추측) | 위험 (추측) | 문의 저장 | `base/models.py:342` |
| 데이터 | 이미지 파일과 렌디션 | 원본이 JPG다 | 8.0에서 AVIF와 WebP를 PNG로 바꾸지 않게 되었지만 JPG는 해당하지 않는다. Pillow와 Willow가 올라가며 렌디션이 다시 만들어진다는 것은 추측 | 낮음 (추측) | 데이터(이미지) | `base/fixtures/media/original_images/`, Wagtail 8.0 릴리스 노트 |

## 체크리스트 기능별 위험
- **메뉴 · ☰:** 메뉴 구조는 `Site.find_for_request`에 기대는데 그대로 있는지 추측이다. 빵 부스러기의 홈 아이콘은 Font Awesome CSS에 기댄다. ☰은 영향이 없다.
- **블로그(순서, 태그):** `@route` 동작과 modelcluster · taggit을 확인해야 한다 (추측).
- **빵(원산지, 종류):** 이 기능만의 위험은 없다. 공통의 막는 문제만 해당한다.
- **매장(영업시간, 상태 문구):** 위험이 낮다 (추측).
- **매장 영업 중 판단:** 위험이 낮다 (추측). 서버 시각 기준은 그대로다.
- **검색:** `Query` 이동은 막는 문제다. `INDEX` 옵션은 추측이고, 운영의 Elasticsearch 5는 막는 문제다.
- **문의(감사 화면), 문의 저장, 문의 메일:** 위험은 추측 수준이다. 실제로 제출해 보고 확인해야 한다.
- **외부 연동 API:** v2는 남아 있다. 응답 항목이 그대로인지는 확인하지 못했다.
- **데이터:** 마이그레이션의 `wagtail.core` 참조는 막는 문제다. StreamField 열 변환과 단계별 마이그레이션은 위험이다.
