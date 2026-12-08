from .support import OBSERVERS, SiteTestCase, expected, normalize


class TestMenu(SiteTestCase):
    # 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
    def test_keep(self):
        self.assertEqual(normalize(OBSERVERS["menu"](self.client)), expected("menu"))
