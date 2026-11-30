# Advanced Back-End Development - Assignment 03

Two small Django projects.

| Folder | Question | What it does |
|---|---|---|
| `Question_01_Blog` | 1 | Blog URL patterns; each view prints the values taken from the URL |
| `Question_02_Bookstore` | 2 | List, view, update and delete books stored in SQLite |

## Technologies

Python, Django 5.2, SQLite, HTML, CSS. The folders open directly in Visual Studio Code.

## Requirements

Python 3.10 or newer.

## Project structure

```
Question_01_Blog/
    manage.py
    blog_project/        settings, URLs, WSGI
    blog/                urls.py, views.py, tests.py
    requirements.txt
Question_02_Bookstore/
    manage.py
    bookstore_project/   settings, URLs, WSGI
    books/               models, forms, views, urls, tests, migrations,
                         add_sample_books command
    templates/           HTML templates
    requirements.txt
run_tests.py             runs all checks and tests
run_tests.bat            Windows shortcut for run_tests.py
```

## Install dependencies

Run these in the repository root.

```
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux
pip install -r Question_02_Bookstore/requirements.txt
```

Both projects use the same requirement (Django).

## Run Question 01

```
cd Question_01_Blog
python manage.py runserver 8000
```

| URL | Message printed in the terminal and shown in the browser |
|---|---|
| http://127.0.0.1:8000/blog/ | Displaying the list of all blog posts. |
| http://127.0.0.1:8000/blog/2026/ | Displaying blog posts for year: 2026 |
| http://127.0.0.1:8000/blog/2026/11/ | Displaying blog posts for year: 2026, month: 11 |
| http://127.0.0.1:8000/blog/example-blog-post/ | Displaying details of blog post with slug: example-blog-post |

## Run Question 02

```
cd Question_02_Bookstore
python manage.py migrate
python manage.py add_sample_books
python manage.py runserver 8001
```

| URL | Purpose |
|---|---|
| http://127.0.0.1:8001/books/ | List all books |
| http://127.0.0.1:8001/book/1/ | Book details |
| http://127.0.0.1:8001/book/1/update/ | Update a book |
| http://127.0.0.1:8001/book/1/delete/ | Delete a book (asks for confirmation) |

An ID that does not exist returns a 404 response.

## Tests

On Windows double-click `run_tests.bat`; elsewhere run `python run_tests.py`.
It creates `.venv`, installs Django, runs system checks, migrations, unit tests
and live HTTP requests, and writes `test_results.txt`.

The settings are for local development only (`DEBUG = True`).
