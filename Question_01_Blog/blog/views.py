"""Views for the blog application.

Each view prints the values retrieved from the URL to the console and
returns the same message to the browser (a view must return a response).
"""
from django.http import HttpResponse


def _show(message):
    print(message, flush=True)
    return HttpResponse(message, content_type="text/plain")


def post_list(request):
    """/blog/ - list of all blog posts."""
    return _show("Displaying the list of all blog posts.")


def posts_by_year(request, year):
    """/blog/<year>/ - posts published in a specific year."""
    return _show(f"Displaying blog posts for year: {year}")


def posts_by_month(request, year, month):
    """/blog/<year>/<month>/ - posts published in a year and month."""
    return _show(f"Displaying blog posts for year: {year}, month: {month}")


def post_detail(request, slug):
    """/blog/<slug>/ - details of one post identified by its slug."""
    return _show(f"Displaying details of blog post with slug: {slug}")
