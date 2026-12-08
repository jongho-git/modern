from .support import OBSERVERS, SiteTestCase, expected, normalize


class TestContactSaved(SiteTestCase):
    # 문의 저장: 보낸 문의가 DB에 쌓여 관리자 화면에서 보인다
    def test_keep(self):
        self.assertEqual(normalize(OBSERVERS["contact_saved"](self.client)), expected("contact_saved"))
