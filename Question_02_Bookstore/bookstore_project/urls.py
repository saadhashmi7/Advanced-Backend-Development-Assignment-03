"""Project URL configuration."""
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", include("books.urls")),
    # Matches only the bare site root, which redirects to the book list.
    path("", RedirectView.as_view(pattern_name="books:book_list")),
]
