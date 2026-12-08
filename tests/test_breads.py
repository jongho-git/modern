from .support import OBSERVERS, SiteTestCase, expected, normalize


class TestBreads(SiteTestCase):
    # 빵: 빵마다 원산지와 종류가 보인다
    def test_keep(self):
        self.assertEqual(normalize(OBSERVERS["breads"](self.client)), expected("breads"))
