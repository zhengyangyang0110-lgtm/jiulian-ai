"""Build the static site into an empty directory for a GitHub Pages project URL."""
import argparse
import json
import re
import shutil
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("destination", type=Path)
parser.add_argument("repository", help="GitHub repository name, or . for a root site")
args = parser.parse_args()
if not re.fullmatch(r"[A-Za-z0-9_.-]+", args.repository):
    parser.error("Invalid repository name")
prefix = "" if args.repository == "." else "/" + args.repository
out = args.destination
if out.exists() and any(out.iterdir()):
    parser.error("Destination must be empty")
source = Path(__file__).resolve().parents[1] / "jiulian"
shutil.copytree(source, out, dirs_exist_ok=True)
html = (out / "index.html").read_text()
# Keep existing inline scripts byte-for-byte for their CSP hashes.
html = re.sub(r'((?:href|src)=")/(?=[^/])', lambda m: m[1] + prefix + "/", html)
(out / "index.html").write_text(html)
studies = json.loads((source / "study-data.js").read_text().partition(" = ")[2].strip().rstrip(";"))
for file in [out / "study-data.js", *(out / "assets").glob("*.js"), *(out / "assets").glob("*.css")]:
    if file.name.startswith("three-"):
        continue
    code = file.read_text()
    code = re.sub(r'(?<=["`(])/(?=(?:models|assets|marks|img|fonts|audio|work)/|study-data\.js)', lambda _: prefix + "/", code)
    if file.name.startswith("index-") and file.suffix == ".js":
        # The router uses site-relative paths internally. Translate only at the browser boundary.
        code = code.replace('location.pathname', 'sitePath(location.pathname)').replace('Gu(new URL(t.href).pathname)', 'Gu(sitePath(new URL(t.href).pathname))')
        code = code.replace('history.pushState(', 'pushSitePath(').replace('history.replaceState(', 'replaceSitePath(')
        code = code.replace('href="${Wu(e)}', 'href="' + prefix + '${Wu(e)}').replace('href="/projects/', 'href="' + prefix + '/projects/').replace('href^="/projects/', 'href^="' + prefix + '/projects/')
        code = code.replace('return`/`+e', 'return`' + prefix + '/`+e').replace('Op=location.origin,', 'Op=location.origin+' + json.dumps(prefix) + ',')
        code = 'const pagesPrefix = ' + json.dumps(prefix) + ';\n' + '''function sitePath(path) {
  if (path === pagesPrefix) return "/";
  return path.startsWith(pagesPrefix + "/") ? path.slice(pagesPrefix.length) : path;
}
function pushSitePath(state, title, path) { history.pushState(state, title, pagesPrefix + path); }
function replaceSitePath(state, title, path) { history.replaceState(state, title, pagesPrefix + path); }
''' + code
    file.write_text(code)
routes = ["about", "clients", "contact", "404", "planning", "understanding", "memory", "practice", "review"]
routes.extend("projects/" + study["image"] for study in studies)
for route in routes:
    directory = out / route
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "index.html").write_text(html)
(out / "404.html").write_text(html)
(out / ".nojekyll").touch()
