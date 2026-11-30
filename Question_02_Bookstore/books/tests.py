from decimal import Decimal

from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import resolve

from .models import Book


class BookViewTests(TestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title="Test Book", author="Test Author",
            price=Decimal("100.00"), published_year=2020, stock=2,
        )
        self.url = f"/book/{self.book.pk}/"
        self.data = {
            "title": "Updated Book", "author": "New Author",
            "price": "150.50", "published_year": 2021,
            "stock": 5, "description": "Changed",
        }

    def test_each_url_reaches_its_own_view(self):
        for url, view_name in (
            ("/books/", "books:book_list"),
            ("/book/1/", "books:book_detail"),
            ("/book/1/update/", "books:book_update"),
            ("/book/1/delete/", "books:book_delete"),
        ):
            self.assertEqual(resolve(url).view_name, view_name, url)

    def test_root_redirects_to_book_list(self):
        self.assertRedirects(self.client.get("/"), "/books/")

    def test_list(self):
        self.assertContains(self.client.get("/books/"), "Test Book")

    def test_detail(self):
        self.assertContains(self.client.get(self.url), "Test Author")

    def test_update_form_is_shown(self):
        response = self.client.get(self.url + "update/")
        self.assertContains(response, "csrfmiddlewaretoken")

    def test_update_saves_to_database(self):
        response = self.client.post(self.url + "update/", self.data)
        self.assertRedirects(response, self.url)
        self.book.refresh_from_db()
        self.assertEqual(self.book.title, "Updated Book")
        self.assertEqual(self.book.price, Decimal("150.50"))

    def test_invalid_update_is_rejected(self):
        response = self.client.post(self.url + "update/",
                                    {**self.data, "price": "-1"})
        self.assertEqual(response.status_code, 200)
        self.book.refresh_from_db()
        self.assertEqual(self.book.title, "Test Book")

    def test_get_on_delete_does_not_delete(self):
        self.assertContains(self.client.get(self.url + "delete/"),
                            "Are you sure")
        self.assertTrue(Book.objects.filter(pk=self.book.pk).exists())

    def test_post_deletes_from_database(self):
        response = self.client.post(self.url + "delete/")
        self.assertRedirects(response, "/books/")
        self.assertFalse(Book.objects.filter(pk=self.book.pk).exists())

    def test_post_without_csrf_token_is_forbidden(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(self.url + "delete/").status_code, 403)
        self.assertTrue(Book.objects.filter(pk=self.book.pk).exists())

    def test_invalid_id_returns_404(self):
        for url in ("/book/9999/", "/book/9999/update/", "/book/9999/delete/"):
            self.assertEqual(self.client.get(url).status_code, 404, url)

    def test_wrong_method_returns_405(self):
        self.assertEqual(self.client.post("/books/").status_code, 405)

    def test_sample_books_command_is_repeatable(self):
        call_command("add_sample_books", verbosity=0)
        call_command("add_sample_books", verbosity=0)
        self.assertEqual(Book.objects.count(), 5)
