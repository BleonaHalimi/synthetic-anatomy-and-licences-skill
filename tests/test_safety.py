"""Fails if the skill gains code or text that a reader would not expect: network access, dynamic code, hidden text.

A guard against careless or hostile changes, not a proof of safety. Read changes before merging them.
"""

import ast
import unicodedata
from pathlib import Path

ROOT = Path(__file__).parents[1]
SKILL = ROOT / "skills"
IMPORTS = {"numpy", "sys"}  # nothing else, so nothing that opens a connection
SUBPROCESS = set()  # files that may start a process
BANNED_CALLS = {"eval", "exec", "compile", "__import__", "system", "popen", "import_module", "rmtree", "unlink"}


def test_code_does_only_what_is_expected():
    files = list(SKILL.rglob("*.py"))
    for file in files:
        source = file.read_text(encoding="utf8")
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Import | ast.ImportFrom):
                names = [node.module or ""] if isinstance(node, ast.ImportFrom) else [a.name for a in node.names]
                for name in names:
                    top = name.split(".")[0]
                    assert top in IMPORTS, f"{file.name} imports {name}"
                    assert top != "subprocess" or file.name in SUBPROCESS, f"{file.name} starts processes"
            if isinstance(node, ast.Call):
                called = getattr(node.func, "id", getattr(node.func, "attr", ""))
                assert called not in BANNED_CALLS, f"{file.name}:{node.lineno} calls {called}"
                for keyword in node.keywords:
                    on = not (isinstance(keyword.value, ast.Constant) and keyword.value.value is False)
                    assert not (keyword.arg in ("shell", "allow_pickle") and on), f"{file.name}:{node.lineno}"
    assert files or not list(SKILL.rglob("scripts"))


def test_no_hidden_text_or_unexpected_files():
    for file in SKILL.rglob("*"):
        if not file.is_file() or {"__pycache__", "output"} & set(file.parts):
            continue
        assert file.suffix in {".md", ".py", ".toml"}, f"unexpected file {file.name}"
        text = file.read_text(encoding="utf8")
        hidden = [c for c in text if unicodedata.category(c) in ("Cf", "Co", "Cc") and c not in "\n\t\r"]
        assert not hidden and "<!--" not in text, f"hidden text in {file.name}"
