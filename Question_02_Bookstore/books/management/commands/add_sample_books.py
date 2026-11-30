"""Usage: python manage.py add_sample_books"""
from decimal import Decimal

from django.core.management.base import BaseCommand

from books.models import Book

# title, author, price (PKR), year first published, stock
SAMPLE_BOOKS = [
    ("Clean Code", "Robert C. Martin", "2500.00", 2008, 6),
    ("The Pragmatic Programmer", "Andrew Hunt and David Thomas", "3200.00", 1999, 4),
    ("Python Crash Course", "Eric Matthes", "2800.00", 2015, 10),
    ("Introduction to Algorithms", "Thomas H. Cormen et al.", "4500.00", 1990, 3),
]


class Command(BaseCommand):
    help = "Add sample books to the database (safe to run more than once)."

    def handle(self, *args, **options):
        added = 0
        for title, author, price, year, stock in SAMPLE_BOOKS:
            _, created = Book.objects.get_or_create(
                title=title,
                author=author,
                defaults={
                    "price": Decimal(price),
                    "published_year": year,
                    "stock": stock,
                    "description": f"Sample record for {title}.",
                },
            )
            added += created
        self.stdout.write(self.style.SUCCESS(f"Added {added} sample book(s)."))
