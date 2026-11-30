from contextlib import redirect_stdout
from io import StringIO

from django.test import SimpleTestCase
from django.urls import resolve


class BlogUrlTests(SimpleTestCase):
    def check(self, url, view_name, kwargs, expected):
        match = resolve(url)
        self.assertEqual(match.view_name, view_name)
        self.assertEqual(match.kwargs, kwargs)
        output = StringIO()
        with redirect_stdout(output):
            response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode(), expected)
        self.assertEqual(output.getvalue().strip(), expected)

    def test_post_list(self):
        self.check("/blog/", "blog:post_list", {},
                   "Displaying the list of all blog posts.")

    def test_posts_by_year(self):
        self.check("/blog/2026/", "blog:posts_by_year", {"year": 2026},
                   "Displaying blog posts for year: 2026")

    def test_posts_by_month(self):
        self.check("/blog/2026/11/", "blog:posts_by_month",
                   {"year": 2026, "month": 11},
                   "Displaying blog posts for year: 2026, month: 11")

    def test_post_detail(self):
        self.check("/blog/example-blog-post/", "blog:post_detail",
                   {"slug": "example-blog-post"},
                   "Displaying details of blog post with slug: example-blog-post")

    def test_unmatched_url_returns_404(self):
        self.assertEqual(self.client.get("/blog/not a slug/").status_code, 404)
