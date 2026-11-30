from django.urls import path

from . import views

app_name = "books"

urlpatterns = [
    path("books/", views.book_list, name="book_list"),
    path("book/<int:book_id>/", views.book_detail, name="book_detail"),
    path("book/<int:book_id>/update/", views.book_update, name="book_update"),
    path("book/<int:book_id>/delete/", views.book_delete, name="book_delete"),
]
