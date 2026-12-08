from .support import OBSERVERS, SiteTestCase, expected, normalize


class TestLocationStatus(SiteTestCase):
    # 원본 버그(지킴): is_open()이 요일을 strftime('%a')로 'TUE' · 'THU'로 만들지만 데이터는 'TUES' · 'THUR'라
    # 화 · 목요일에는 영업시간 안이어도 늘 closed로 보인다(bakerydemo/locations/models.py:185-192).
    # 매장 영업 중 판단: 지금 요일과 시각에 맞게 "영업 중" · "영업 종료" 문구가 나온다
    def test_keep(self):
        self.assertEqual(normalize(OBSERVERS["location_status"](self.client)), expected("location_status"))
