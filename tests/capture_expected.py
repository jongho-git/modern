"""원본(legacy-start · .venv)의 「지금 동작」을 tests/expected/ 에 담는다. 사람이 실행한다.

    .\\.venv\\Scripts\\python.exe manage.py test tests.capture_expected

- 파일 이름이 test 로 시작하지 않아 보통의 `manage.py test`에는 끼지 않는다.
- Wagtail 2.16 이 아니면 담지 않는다(새 판의 값을 기대값으로 옮기지 않으려고).
- 환경 변수 CAPTURE_DIR 를 주면 그 폴더에 담는다(시험 삼아 돌려 볼 때).
"""
import json
import os
import platform
from pathlib import Path

import django
import wagtail
from django.db import transaction

from .support import EXPECTED_DIR, OBSERVERS, SiteTestCase, normalize


class CaptureExpected(SiteTestCase):
    def test_capture(self):
        if not wagtail.__version__.startswith("2.16"):
            self.fail(f"원본이 아니다(Wagtail {wagtail.__version__}). 기대값은 2.16 원본에서만 담는다.")
        out_dir = Path(os.environ.get("CAPTURE_DIR") or EXPECTED_DIR)
        out_dir.mkdir(parents=True, exist_ok=True)
        meta = {
            "source": "legacy-start 원본",
            "python": platform.python_version(),
            "django": django.get_version(),
            "wagtail": wagtail.__version__,
        }
        for name, observe in OBSERVERS.items():
            # 테스트마다 DB가 새로 시작하듯, 기능마다 바꾼 데이터(문의 제출 등)를 되돌린다.
            with transaction.atomic():
                self.client.logout()
                data = {"meta": meta, "observed": normalize(observe(self.client))}
                transaction.set_rollback(True)
            (out_dir / f"{name}.json").write_text(
                json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
