import ast
from pathlib import Path

import pytest

from backend.src.greeneye.recognition.domain import Confidence


def test_boundaries():
    for file in Path("backend/src/greeneye").glob("*/*.py"):
        if file.stem not in ("domain", "application"):
            continue
        for stmt in ast.walk(ast.parse(file.read_text(encoding="utf8"))):
            imports = []
            if isinstance(stmt, ast.ImportFrom):
                imports = [stmt.module or ""]
            if isinstance(stmt, ast.Import):
                imports = [i.name for i in stmt.names]
            for name in imports:
                assert not set(name.split(".")) & {
                    "fastapi",
                    "torch",
                    "sqlalchemy",
                    "infrastructure",
                    "interfaces",
                    "database",
                    "pydantic",
                    "PIL",
                }, file


def test_confidence():
    assert not Confidence(0.049).recordable
    assert Confidence(0.05).recordable
    assert not Confidence(0.499).recognized
    assert Confidence(0.5).recognized
    with pytest.raises(ValueError):
        Confidence(1.1)
