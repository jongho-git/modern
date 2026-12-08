from .support import OBSERVERS, SiteTestCase, expected, normalize


class TestLocationHours(SiteTestCase):
    # 매장: 영업시간과 영업 상태 문구가 보인다
    def test_keep(self):
        self.assertEqual(normalize(OBSERVERS["location_hours"](self.client)), expected("location_hours"))
