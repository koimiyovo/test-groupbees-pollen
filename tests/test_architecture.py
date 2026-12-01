import ast
from pathlib import Path

SRC = Path(__file__).parent.parent / "src" / "stock"


def _imports(layer: str) -> set[str]:
    found: set[str] = set()
    for f in (SRC / layer).rglob("*.py"):
        for node in ast.walk(ast.parse(f.read_text())):
            if isinstance(node, ast.ImportFrom) and node.module:
                found.add(node.module)
            elif isinstance(node, ast.Import):
                found.update(a.name for a in node.names)
    return found


def test_given_domain_layer_when_checking_imports_then_it_depends_on_no_outer_layer():
    assert not [m for m in _imports("domain") if ".application" in m or ".infrastructure" in m]


def test_given_application_layer_when_checking_imports_then_it_does_not_depend_on_infrastructure():
    assert not [m for m in _imports("application") if ".infrastructure" in m]
