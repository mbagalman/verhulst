"""Keep the user documentation consistent with the library."""

import inspect
import re
from pathlib import Path

import pytest

import verhulst

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
USER_DOCS = [README, ROOT / "CHANGELOG.md", *sorted((ROOT / "docs").glob("*.md"))]

pytestmark = pytest.mark.skipif(not (ROOT / "docs").is_dir(), reason="docs not available")


def _read(path):
    return path.read_text(encoding="utf-8")


def _blocks(kind):
    return re.findall(rf"```{kind}\n(.*?)```", _read(README), re.S)


def _slug(heading):
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def test_public_functions_have_docstrings():
    for name in verhulst.__all__:
        obj = getattr(verhulst, name)
        if inspect.isfunction(obj):
            assert obj.__doc__, name


def test_api_reference_covers_every_argument():
    api = _read(ROOT / "docs" / "api.md")
    for name in inspect.signature(verhulst.analyze_growth).parameters:
        assert f"`{name}`" in api or f"{name}=" in api, name
    for name in verhulst.__all__:
        assert name in api, name


@pytest.mark.parametrize("path", USER_DOCS, ids=lambda p: p.name)
def test_user_docs_have_no_internal_references(path):
    assert not re.search(r"\bT-\d+\b|docs/internal|cumulative.max|\bv1\b", _read(path))


@pytest.mark.parametrize("path", [*USER_DOCS, ROOT / "CONTRIBUTING.md"], ids=lambda p: p.name)
def test_links_resolve(path):
    for link in re.findall(r"\]\(([^)\s]+)\)", _read(path)):
        prefix = re.match(r"https://github\.com/mbagalman/verhulst/(?:blob|tree)/main/", link)
        if prefix:
            base, link = ROOT, link[prefix.end():]
        elif link.startswith("http"):
            continue
        else:
            base = path.parent
        target, _, anchor = link.partition("#")
        resolved = base / target if target else path
        assert resolved.exists(), link
        if anchor:
            headings = re.findall(r"^#+ (.+)$", _read(resolved), re.M)
            assert anchor in {_slug(h) for h in headings}, link


def test_readme_quick_start(capsys):
    blocks = _blocks("python")
    namespace = {}
    exec(blocks[0], namespace)
    assert capsys.readouterr().out.splitlines()[0] == _blocks("text")[0].splitlines()[0]

    for block in blocks:
        if "import" not in block:
            exec(block, namespace)
    out = capsys.readouterr().out
    assert "Ceiling between" in out
