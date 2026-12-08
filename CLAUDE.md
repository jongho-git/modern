# bakerydemo — 레거시 현대화

2022년에 멈춘 Wagtail 사이트(Wagtail 2.16 · Django 4.0 · Python 3.10)를 **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다.
유저가 쓰는 기능은 그대로 둔다. 지킬 기능은 `notes/request.md`의 「유지할 기능」이고, 올리기를 막는 문제는 `notes/problems.md`에 있다.

## 폴더

| 폴더 | Claude 권한 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/expected/` | 고치지 않는다 |
| `requirements/` | 묻고 고친다 |
| `.claude/` | 묻고 고친다 |

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 명령은 이 `bakerydemo` 폴더에서 실행한다.

| OS · 셸 | 앱 Python |
|---|---|
| Windows PowerShell | `.\.venv\Scripts\python.exe` |
| Windows Git Bash | `.venv/Scripts/python.exe` |

- 서버: `.\.venv\Scripts\python.exe manage.py runserver 8040` (유저 화면 http://127.0.0.1:8040/)
- 테스트: `.\.venv\Scripts\python.exe manage.py test`
- 답과 보고는 한국어로 쓴다.

## 검사 명령

묻지 않고 실행해도 되는 명령이다. 한 줄에 하나씩 실행한다.

| 하는 일 | 명령 (Windows PowerShell) |
|---|---|
| Django 점검 | `.\.venv\Scripts\python.exe manage.py check` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` |
| 마이그레이션 빠짐 확인 | `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run` |

- 설치(`pip install` · `kituv.py`)와 가상환경 만들기는 검사 명령이 아니다. 실행 전에 사람에게 묻는다.

## 이름 규칙

- 테스트: `tests/test_<기능>.py`. 테스트마다 바로 위 주석 한 줄에 그 테스트가 지키는 기능 이름을 `notes/keep.md`의 말 그대로 적는다.
- 기대값: `tests/expected/`에 2022년 원본이 실제로 낸 출력(화면 HTML · API JSON)을 둔다. 담는 명령은 Claude가 만들고 실행은 사람이 한다.
- 메모: `notes/analysis-P-NN.md`(원인 분석) · `notes/review-P-NN.md`(코드 리뷰). 여러 문제를 함께 다루면 `P-01-08`처럼 범위로 쓴다.
- 기준 태그: `legacy-start`(2022년 원본). 리뷰는 이 태그부터의 diff를 본다.

## 보고 틀

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 내가 판단할 것: 사람이 정하거나 직접 확인할 것

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 공통 규칙

- 목표 판으로 한 번에 올린다. Wagtail · Django · Python 모두 중간 판(예: Wagtail 4.1 · 5.2 · 6.3)을 거치지 않는다. `notes/problems.md`에서 「얽힘」으로 묶인 문제는 함께 분석하고 함께 고친다.
- plan mode는 파일 여럿을 고치는 큰 수정에서만 쓴다. 원인 분석과 테스트 만들기는 계획 승인 없이 바로 한다.
- 테스트가 실패하면 테스트와 기대값은 고치지 않고 그대로 둔 채 멈추고 사람에게 알린다.
- 태그는 사람이 한다. `git tag`를 하지 않는다. 커밋과 push는 사람이 시킬 때만 한다.
