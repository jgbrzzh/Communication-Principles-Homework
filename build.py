"""Build the offline reading edition from the chapter Markdown."""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "handout"
OUTPUT = ROOT / "docs"


def build():
    chapters = sorted(SOURCE.glob("[0-9][0-9].md"))
    sources = chapters + [SOURCE / "methods.md"]
    manuscript = "\n\n".join(path.read_text(encoding="utf-8") for path in sources)
    for asset in re.findall(r"\]\((assets/[^)]+)\)", manuscript):
        if not (OUTPUT / asset).is_file():
            raise ValueError(f"Missing figure: {asset}")

    result = subprocess.run(
        ["pandoc", "--from=markdown+tex_math_dollars", "--to=html5",
         "--section-divs", "--shift-heading-level-by=1", "--mathml",
         "--toc", "--toc-depth=3", "--template=site/page.html"],
        cwd=ROOT, input=manuscript, capture_output=True, encoding="utf-8", check=True,
    )
    if result.stderr.strip():
        raise RuntimeError(result.stderr)
    page = result.stdout.replace("<mi>−</mi>", '<mo form="prefix">−</mo>')
    targets = re.findall(r'\bid="([^"]+)"', page)
    if len(targets) != len(set(targets)):
        raise ValueError("Duplicate page anchors")
    missing = set(re.findall(r'href="#([^"]+)"', page)) - set(targets)
    if missing:
        raise ValueError(f"Unresolved links: {sorted(missing)}")
    (OUTPUT / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    build()
