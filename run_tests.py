"""Set up a virtual environment, test both projects, write test_results.txt."""
import http.cookiejar
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOG = []
FAILURES = []


def log(text=""):
    # Remove local folder names so the report holds no personal paths.
    text = text.replace(str(ROOT), "<project>").replace(str(Path.home()), "<home>")
    print(text, flush=True)
    LOG.append(text)


def check(ok, label):
    log(f"[{'PASS' if ok else 'FAIL'}] {label}")
    if not ok:
        FAILURES.append(label)


def run(args, cwd, env=None):
    result = subprocess.run(args, cwd=cwd, env=env, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log(result.stdout.rstrip())
    check(result.returncode == 0, " ".join(map(str, args[1:])))
    return result.returncode == 0


def request(opener, url, data=None):
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    try:
        with opener.open(url, body, timeout=10) as response:
            return response.status, response.read().decode()
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode(errors="replace")


def start_server(python, cwd, port, env, output):
    server = subprocess.Popen(
        [python, "manage.py", "runserver", f"127.0.0.1:{port}", "--noreload"],
        cwd=cwd, env=env, stdout=output, stderr=subprocess.STDOUT)
    for _ in range(60):
        time.sleep(0.5)
        if server.poll() is not None:
            break
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=2)
            break
        except urllib.error.HTTPError:
            break
        except OSError:
            continue
    return server


def live_blog(python, env):
    log("\n--- Question 01: live server requests ---")
    cwd, base = ROOT / "Question_01_Blog", "http://127.0.0.1:8765"
    opener = urllib.request.build_opener()
    with tempfile.TemporaryFile("w+") as output:
        server = start_server(python, cwd, 8765, env, output)
        try:
            for path in ("/blog/", "/blog/2026/", "/blog/2026/11/",
                         "/blog/example-blog-post/"):
                status, text = request(opener, base + path)
                check(status == 200, f"GET {path} -> {status}: {text}")
        finally:
            server.terminate()
            server.wait()
        output.seek(0)
        console = output.read()
    log("Server console output:")
    log(console.rstrip())
    check("year: 2026, month: 11" in console, "values were printed to the console")


def live_bookstore(python, env):
    log("\n--- Question 02: live server requests ---")
    cwd, base = ROOT / "Question_02_Bookstore", "http://127.0.0.1:8766"
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))

    def token(path):
        status, page = request(opener, base + path)
        check(status == 200, f"GET {path} -> {status}")
        found = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', page)
        return found.group(1) if found else ""

    with tempfile.TemporaryDirectory() as folder:
        env = dict(env, BOOKSTORE_DB_PATH=str(Path(folder) / "live.sqlite3"))
        run([python, "manage.py", "migrate", "--noinput"], cwd, env)
        run([python, "manage.py", "add_sample_books"], cwd, env)
        with tempfile.TemporaryFile("w+") as output:
            server = start_server(python, cwd, 8766, env, output)
            try:
                status, page = request(opener, base + "/books/")
                check(status == 200 and "Clean Code" in page,
                      f"GET /books/ -> {status}, sample books listed")
                status, page = request(opener, base + "/book/1/")
                check(status == 200, f"GET /book/1/ -> {status}")
                data = {"csrfmiddlewaretoken": token("/book/1/update/"),
                        "title": "Live Updated Title", "author": "Tester",
                        "price": "999.00", "published_year": "2020",
                        "stock": "1", "description": "live test"}
                status, page = request(opener, base + "/book/1/update/", data)
                check(status == 200 and "Live Updated Title" in page,
                      f"POST /book/1/update/ -> {status}, change saved")
                data = {"csrfmiddlewaretoken": token("/book/1/delete/")}
                status, page = request(opener, base + "/book/1/delete/", data)
                check(status == 200, f"POST /book/1/delete/ -> {status}")
                for path in ("/book/1/", "/book/9999/", "/book/9999/update/",
                             "/book/9999/delete/"):
                    status, _ = request(opener, base + path)
                    check(status == 404, f"GET {path} -> {status} (expected 404)")
            finally:
                server.terminate()
                server.wait()


def main():
    folder = ROOT / ".venv"
    if not folder.exists():
        venv.create(folder, with_pip=True)
    sub = "Scripts/python.exe" if os.name == "nt" else "bin/python"
    python = str(folder / sub)
    env = dict(os.environ, PYTHONUNBUFFERED="1")
    log(f"Python {sys.version.split()[0]} on {sys.platform}")
    installed = run([python, "-m", "pip", "install", "-q", "-r",
                     str(ROOT / "Question_02_Bookstore" / "requirements.txt")],
                    ROOT, env)
    if installed:
        run([python, "-m", "django", "--version"], ROOT, env)
        for name in ("Question_01_Blog", "Question_02_Bookstore"):
            log(f"\n--- {name} ---")
            cwd = ROOT / name
            run([python, "manage.py", "check"], cwd, env)
            if name == "Question_02_Bookstore":
                run([python, "manage.py", "makemigrations", "--check",
                     "--dry-run"], cwd, env)
                run([python, "manage.py", "migrate", "--noinput"], cwd, env)
            run([python, "manage.py", "test", "-v", "2"], cwd, env)
        live_blog(python, env)
        live_bookstore(python, env)
    log("\nRESULT: " + ("ALL CHECKS PASSED" if not FAILURES
                        else f"{len(FAILURES)} CHECK(S) FAILED"))
    (ROOT / "test_results.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
