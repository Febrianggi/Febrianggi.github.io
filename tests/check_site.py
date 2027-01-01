"""Open pages of the site in Chrome the way GitHub Pages serves them, and stop on anything broken.

    python tests/check_site.py index.html dashboard/index.html

Each page is opened at desktop and phone width and every tab is clicked. The check fails on script errors,
missing files, links to files that do not exist, empty pages and sideways scrolling on a phone.
Needs Google Chrome and `pip install playwright`.
"""
import json
import os
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def exists(url, base):
    """True when a link inside the site points at a real file, with the same upper and lower case."""
    path = ROOT
    for part in Path(unquote(urlsplit(url).path[len(urlsplit(base).path):])).parts:
        if not path.is_dir() or part not in os.listdir(path):
            return False
        path /= part
    return path.is_file() or (path / "index.html").is_file()


def main(pages):
    problems = []
    for file in [*ROOT.glob("data/**/*.json"), *ROOT.glob("dashboard/**/*.json")]:
        try:
            json.loads(file.read_text(encoding="utf-8-sig"))
        except ValueError as e:
            problems.append(f"{file.relative_to(ROOT)}: not valid JSON ({e})")

    # Served from the folder above, so the address is /<repository>/ like on GitHub Pages.
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=ROOT.parent))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/{ROOT.name}/"
    clicked = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        for name in pages:
            for width in (1280, 390):
                page = browser.new_page(viewport={"width": width, "height": 800}, reduced_motion="reduce")
                found = []
                page.on("pageerror", lambda e: found.append(f"script error: {e}"))
                # A file from another site that fails to load is not ours to fix, so only our own count.
                page.on("console", lambda m: found.append(f"console: {m.text}")
                        if m.type == "error" and "Failed to load resource" not in m.text else None)
                page.on("response", lambda r: found.append(f"{r.status} {r.url}")
                        if r.status >= 400 and r.url.startswith(f"http://127.0.0.1:{server.server_port}/") else None)
                page.goto(base + name, wait_until="load")
                page.wait_for_timeout(1500)
                tabs, links = page.locator("[role=tab]"), set()
                for i in range(max(tabs.count(), 1)):
                    if tabs.count() and tabs.nth(i).is_visible():
                        tabs.nth(i).click()
                        page.wait_for_timeout(300)
                        clicked += 1
                    links |= set(page.eval_on_selector_all("a[href]", "all => all.map(a => a.href)"))
                    text, wide = page.evaluate("[document.body.innerText.length, document.documentElement.scrollWidth - innerWidth]")
                    if text < 200:
                        found.append("page is almost empty")
                    if wide > 1:
                        found.append(f"scrolls sideways by {wide} px")
                found += [f"link to a missing file: {u}" for u in links if u.startswith(base) and not exists(u, base)]
                problems += [f"{name} ({width} px): {f}" for f in dict.fromkeys(found)]
                page.close()
        browser.close()
    server.shutdown()
    print("\n".join(problems) or f"OK: {len(pages)} pages at 2 widths, {clicked} tabs opened")
    return bool(problems)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["index.html"]))
