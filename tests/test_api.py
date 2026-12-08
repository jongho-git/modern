from .support import OBSERVERS, SiteTestCase, expected, normalize


class TestApi(SiteTestCase):
    # 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
    def test_keep(self):
        self.assertEqual(normalize(OBSERVERS["api"](self.client)), expected("api"))
