from .support import OBSERVERS, SiteTestCase, expected, normalize


class TestData(SiteTestCase):
    # 데이터: DB의 페이지와 이미지가 그대로다
    def test_keep(self):
        self.assertEqual(normalize(OBSERVERS["data"](self.client)), expected("data"))
