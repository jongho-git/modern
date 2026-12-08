from .support import OBSERVERS, SiteTestCase, expected, normalize


class TestContactThanks(SiteTestCase):
    # 문의: 문의를 보내면 감사 화면이 뜬다
    def test_keep(self):
        self.assertEqual(normalize(OBSERVERS["contact_thanks"](self.client)), expected("contact_thanks"))
