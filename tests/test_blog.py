from .support import OBSERVERS, SiteTestCase, expected, normalize


class TestBlog(SiteTestCase):
    # 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
    def test_keep(self):
        self.assertEqual(normalize(OBSERVERS["blog"](self.client)), expected("blog"))
