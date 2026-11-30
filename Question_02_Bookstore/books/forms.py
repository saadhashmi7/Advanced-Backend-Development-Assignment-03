from django import forms

from .models import Book


class BookForm(forms.ModelForm):
    """Form used to update the details of a book."""

    class Meta:
        model = Book
        fields = ["title", "author", "price", "published_year",
                  "stock", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}
