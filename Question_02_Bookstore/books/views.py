from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe

from .forms import BookForm
from .models import Book


@require_safe
def book_list(request):
    """/books/ - list all books."""
    books = Book.objects.all()
    return render(request, "books/book_list.html", {"books": books})


@require_safe
def book_detail(request, book_id):
    """/book/<book_id>/ - details of one book (404 if it does not exist)."""
    book = get_object_or_404(Book, pk=book_id)
    return render(request, "books/book_detail.html", {"book": book})


@require_http_methods(["GET", "POST"])
def book_update(request, book_id):
    """/book/<book_id>/update/ - GET shows the form, POST saves changes."""
    book = get_object_or_404(Book, pk=book_id)
    if request.method == "POST":
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            return redirect("books:book_detail", book_id=book.pk)
    else:
        form = BookForm(instance=book)
    # An invalid form changes the in-memory object, so reload it
    # to keep showing the saved title in the page heading.
    saved_book = Book.objects.get(pk=book_id)
    return render(request, "books/book_form.html",
                  {"form": form, "book": saved_book})


@require_http_methods(["GET", "POST"])
def book_delete(request, book_id):
    """/book/<book_id>/delete/ - GET asks to confirm, POST deletes."""
    book = get_object_or_404(Book, pk=book_id)
    if request.method == "POST":
        book.delete()
        return redirect("books:book_list")
    return render(request, "books/book_confirm_delete.html", {"book": book})
