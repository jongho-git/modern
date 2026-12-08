from .support import OBSERVERS, SiteTestCase, expected, normalize


class TestSearch(SiteTestCase):
    # 원본 버그(지킴): 빵 결과의 머리 글이 「Bread」로, 다른 유형과 달리 콜론이 없다(templates/search/search_results.html).
    # 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
    def test_keep(self):
        self.assertEqual(normalize(OBSERVERS["search"](self.client)), expected("search"))
