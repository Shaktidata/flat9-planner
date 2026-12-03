"""Build the Architectural Reveal prototype (standalone page, not linked from the planner).

src/reveal/reveal.html   the Reveal page: styles, overlay and the Reveal code
src/app.html             read only: five engine sections are copied verbatim so the
                         home and its furniture are built by exactly the planner's code
src/properties/*.js      the homes, as in build.py

Writes:
  reveal/index.html            full page for GitHub Pages (…/flat9-planner/reveal/)
  dist/reveal-preview.html     the same page without the <head> wrapper, for the Claude preview

Run:  python3 build_reveal.py
"""
from pathlib import Path

root = Path(__file__).parent
app = (root / "src" / "app.html").read_text(encoding="utf-8")
page = (root / "src" / "reveal" / "reveal.html").read_text(encoding="utf-8")


def section(start, end):
    """Text of src/app.html from the line that starts with `start` up to the line that starts with `end`."""
    a = app.find("\n" + start)
    b = app.find("\n" + end, a + 1)
    if a < 0 or b < 0:
        raise SystemExit(f"src/app.html: could not find the section {start!r} … {end!r}")
    return app[a + 1:b + 1]


# HOMES + CATALOGUE (home data, plan->world conversion, furniture catalogue)
homes_cat = section("/* ================= HOMES", "/* ================= THREE SETUP")
# MATERIALS + BUILD THE HOME + FURNITURE BUILDERS (floors, walls, doors, windows, built-ins, furniture)
builders = section("/* ================= MATERIALS", "/* ================= ITEMS")

homes = sorted((root / "src" / "properties").glob("*.js"))
homes.sort(key=lambda p: (p.stem != "flat9", p.stem))
scripts = "\n".join(f"<script>/* {p.name} */\n{p.read_text(encoding='utf-8')}</script>" for p in homes)

for marker in ("<!--PROPERTIES-->", "/*@@HOMES_CATALOGUE@@*/", "/*@@BUILDERS@@*/"):
    if marker not in page:
        raise SystemExit(f"src/reveal/reveal.html is missing the {marker} marker")
body = (page.replace("<!--PROPERTIES-->", scripts, 1)
            .replace("/*@@HOMES_CATALOGUE@@*/", "/* --- copied from src/app.html by build_reveal.py --- */\n" + homes_cat, 1)
            .replace("/*@@BUILDERS@@*/", "/* --- copied from src/app.html by build_reveal.py --- */\n" + builders, 1))

(root / "dist").mkdir(exist_ok=True)
(root / "dist" / "reveal-preview.html").write_text(body, encoding="utf-8")

head = (
    "<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
    "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n"
    "<title>FLAT 09 — Architectural Reveal</title>\n"
)
split = body.index('<canvas id="rv-view"')
html = head + body[:split] + "</head>\n<body>\n" + body[split:] + "\n</body>\n</html>\n"
(root / "reveal").mkdir(exist_ok=True)
(root / "reveal" / "index.html").write_text(html, encoding="utf-8")
print(f"Built reveal/index.html ({len(html):,} bytes) and dist/reveal-preview.html")
