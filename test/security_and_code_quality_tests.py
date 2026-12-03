import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _iter_python_files():
    for path in sorted(ROOT.rglob("*.py")):
        rel_parts = path.relative_to(ROOT).parts
        if ".git" in rel_parts or rel_parts[0] == "test":
            continue
        yield path


def test_no_python_syntax_errors():
    """Verify all Python files parse without SyntaxError."""
    errors = []
    for path in _iter_python_files():
        source = path.read_text(encoding="utf-8", errors="replace")
        try:
            ast.parse(source, filename=str(path))
        except SyntaxError as exc:
            errors.append(f"{path.relative_to(ROOT)}: {exc}")
    assert not errors, f"Syntax errors found: {errors}"


def test_no_unsafe_deserialization():
    """Disallow pickle/cPickle/marshal deserialization calls."""
    pattern = re.compile(r"\b(pickle|cPickle|marshal)\.loads?\s*\(")
    hits = [
        str(p.relative_to(ROOT))
        for p in _iter_python_files()
        if pattern.search(p.read_text(encoding="utf-8", errors="replace"))
    ]
    assert not hits, f"Unsafe deserialization found in: {hits}"


def test_no_unsafe_yaml_load():
    """Disallow yaml.load() without SafeLoader."""
    pattern = re.compile(r"\byaml\.load\s*\(")
    hits = []
    for path in _iter_python_files():
        text = path.read_text(encoding="utf-8", errors="replace")
        for line in text.splitlines():
            if pattern.search(line) and "SafeLoader" not in line and "CSafeLoader" not in line:
                hits.append(f"{path.relative_to(ROOT)}: {line.strip()}")
    assert not hits, f"Unsafe yaml.load found: {hits}"


def test_no_subprocess_shell_true():
    """Disallow subprocess calls with shell=True."""
    pattern = re.compile(r"shell\s*=\s*True")
    hits = [
        str(p.relative_to(ROOT))
        for p in _iter_python_files()
        if pattern.search(p.read_text(encoding="utf-8", errors="replace"))
    ]
    assert not hits, f"shell=True found in: {hits}"


def test_no_eval_or_exec():
    """Disallow dynamic eval() and exec() calls."""
    pattern = re.compile(r"\b(eval|exec)\s*\(")
    hits = [
        str(p.relative_to(ROOT))
        for p in _iter_python_files()
        if pattern.search(p.read_text(encoding="utf-8", errors="replace"))
    ]
    assert not hits, f"eval/exec found in: {hits}"


def test_no_hardcoded_aws_access_keys():
    """Disallow hardcoded AWS access key IDs."""
    pattern = re.compile(r"AKIA[0-9A-Z]{16}")
    hits = [
        str(p.relative_to(ROOT))
        for p in _iter_python_files()
        if pattern.search(p.read_text(encoding="utf-8", errors="replace"))
    ]
    assert not hits, f"Hardcoded AWS key found in: {hits}"
