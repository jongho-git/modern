from .support import OBSERVERS, SiteTestCase, expected, normalize


class TestContactMail(SiteTestCase):
    # 문의 메일: 문의를 보내면 설정한 보내는 주소 · 받는 주소 · 제목으로 메일이 나간다
    def test_keep(self):
        self.assertEqual(normalize(OBSERVERS["contact_mail"](self.client)), expected("contact_mail"))
