# bakerydemo 현대화 검증 기준

- 검증 기준이란 올리기 전후에 바뀌면 안 되는 기능과, 「다 올렸다」고 볼 조건의 목록이다.
- 출처: `notes/request.md`(요청) · `notes/keep.md`(지킬 기능 체크리스트) · `notes/problems.md`(올린 문제 P-01 ~ P-08, P-11 ~ P-13) · `CLAUDE.md`
- 테스트가 「맞다」고 볼 값은 **2022년 원본이 실제로 낸 출력**(`tests/expected/`)이다. 새 판에서 나온 값을 기대값으로 옮기지 않는다.
- 기준 태그: `legacy-start`. 이 태그가 저장소에 있는지는 아직 확인하지 않았다 (추측).

## 목표

| 항목 | 지금 | 목표 |
|---|---|---|
| Python | 3.10.22 (`.venv`) | 3.12 |
| Django | 4.0.10 | 6.0.x |
| Wagtail | 2.16.3 | 8.1.x |
| 올리는 방식 | — | 중간 판 없이 한 번에 (CLAUDE.md 「공통 규칙」) |

## 유지할 기능

`notes/keep.md`의 줄 그대로다. 번호는 기능 → 테스트 → 출력을 잇는 고리다. 「기대값」 칸은 테스트를 만들 때 `tests/expected/`의 파일 이름으로 채운다.

| 번호 | 유지할 기능 | 확인할 결과 | 기대값 |
|---|---|---|---|
| K1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | 모든 화면의 위 메뉴 링크와 ☰ 단추 마크업 | |
| K2 | 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | `/blog/` 글 제목 순서, `/blog/tags/<태그>/`의 글 목록 | |
| K3 | 빵: 빵마다 원산지와 종류가 보인다 | 빵 상세의 Origin · Type 글자 | |
| K4 | 매장: 영업시간과 영업 상태 문구가 보인다 | 매장 상세의 Opening hours 줄 | |
| K5 | 매장 영업 중 판단: 지금 요일과 시각에 맞게 「영업 중」 · 「영업 종료」 문구가 나온다 | 시각을 고정했을 때의 상태 문구 (기대값에 담은 시각이 적혀 있어야 한다) | |
| K6 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | `/search/?q=<검색어>` 결과 목록 | |
| K7 | 문의: 문의를 보내면 감사 화면이 뜬다 | 제출 뒤 감사 문구 | |
| K8 | 문의 저장: 보낸 문의가 DB에 쌓여 관리자 화면에서 보인다 | 제출 수가 1 늘어난다 | |
| K9 | 문의 메일: 설정한 보내는 주소 · 받는 주소 · 제목으로 메일이 나간다 | 메일 1통과 그 From · To · Subject | |
| K10 | 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | 응답 JSON의 키와 값 | |
| K11 | 데이터: DB의 페이지와 이미지가 그대로다 | 페이지 31개 · 이미지 37개 (2026-12-08 `bakerydemodb`에서 셈) | |

## 완료 기준

아래를 모두 만족해야 「다 올렸다」고 본다. 하나라도 사람이 직접 본 것이 아니면 「추측」으로 보고한다.

| 번호 | 기준 | 확인하는 법 |
|---|---|---|
| D1 | 판 | 새 가상환경에서 `pip list`가 Python 3.12 · Django 6.0.x · Wagtail 8.1.x를 보인다 |
| D2 | Django 점검 | `manage.py check`가 오류 0 |
| D3 | 마이그레이션 | `manage.py makemigrations --check --dry-run`이 「No changes detected」 |
| D4 | 기존 DB | `bakerydemodb`의 **사본**에 8.1로 `migrate`가 성공하고, K11의 수가 같다 (P-08) |
| D5 | 테스트 | `manage.py test`가 K1 ~ K11 테스트를 모두 실행해 통과한다. 실행한 테스트 수가 0이거나 K 번호 하나라도 테스트가 없으면 완료가 아니다 |
| D6 | 기대값 | `tests/expected/`가 `legacy-start` 뒤 기대값을 담은 커밋과 같다 (`git diff`가 빈다) |
| D7 | 문제 | `notes/problems.md`의 올린 문제마다 「완료 상태」를 채웠다 |
| D8 | 화면 | 사람이 새 판 서버(8040)에서 K1 ~ K9를 직접 본다 |

## 변경 범위

`notes/problems.md`의 근거에서 정한 범위다. 원인 분석(`notes/analysis-P-NN.md`)에서 좁히거나 넓힐 수 있다. 넓힐 때는 사람이 승인한다.

**고칠 파일**
- 패키지: `requirements/base.txt` · `runtime.txt` (P-01 · P-02, 고치기 전에 묻는다)
- 설정 · URL: `bakerydemo/settings/base.py` · `bakerydemo/urls.py` (P-02 · P-03 · P-05 · P-07)
- 모델 · 블록 · 훅 · 템플릿 태그: `bakerydemo/base/models.py` · `bakerydemo/blog/models.py` · `bakerydemo/breads/models.py` · `bakerydemo/locations/models.py` · `bakerydemo/base/blocks.py` · `bakerydemo/base/wagtail_hooks.py` · `bakerydemo/base/templatetags/navigation_tags.py` · `bakerydemo/base/management/commands/load_initial_data.py` (P-03 · P-04 · P-05 · P-13)
- 검색: `bakerydemo/search/views.py` (P-07)
- 템플릿: `bakerydemo/templates/includes/head.html` (P-06)
- 마이그레이션: `bakerydemo/*/migrations/*.py` (P-03 · P-08)

**고치지 않을 파일**
- `tests/expected/` (CLAUDE.md 「폴더」), 기대값을 담은 커밋 뒤의 `tests/`
- `notes/request.md` · `notes/keep.md` · 이 문서의 「유지할 기능」 · 「완료 기준」
- 원본 가상환경 `.venv`와 작업 DB `bakerydemodb` (새 판은 새 가상환경과 DB 사본에서 돌린다)
- 운영 전용: `requirements/production.txt` · `bakerydemo/settings/production.py` (P-10은 올리지 않음)
- 프런트 정적 파일: `bakerydemo/static/` (☰ · jQuery · Bootstrap은 판 올리기와 무관)
- 그 밖의 템플릿 (`bakerydemo/templates/` 중 `head.html` 밖)
