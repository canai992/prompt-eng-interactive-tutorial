"""Helpers for loading the tutorial's Python modules and notebook code."""

import ast
import importlib.util
import json
import types
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterator, List

REPO_ROOT = Path(__file__).resolve().parent.parent

HINTS_MODULES = {
    "anthropic_1p": REPO_ROOT / "Anthropic 1P" / "hints.py",
    "amazon_bedrock": REPO_ROOT / "AmazonBedrock" / "utils" / "hints.py",
}

HINT_NAME_PATTERN = r"^exercise_\d+(_\d+)+_(hint|solution)$"


def load_module(path: Path, name: str) -> types.ModuleType:
    """Import a module from an arbitrary path, without touching sys.path."""
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load module from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def notebook_paths() -> List[Path]:
    return sorted(REPO_ROOT.glob("**/*.ipynb"))


def code_cells(notebook: Path) -> Iterator[str]:
    """Yield the source of every code cell, with IPython magics stripped."""
    cells = json.loads(notebook.read_text())["cells"]
    for cell in cells:
        if cell["cell_type"] != "code":
            continue
        source = "".join(cell["source"])
        yield "\n".join(
            line
            for line in source.splitlines()
            if not line.lstrip().startswith(("!", "%"))
        )


@dataclass(frozen=True)
class Grader:
    """A `grade_exercise` function extracted from a notebook cell."""

    notebook: Path
    index: int
    source: str

    @property
    def id(self) -> str:
        return f"{self.notebook.relative_to(REPO_ROOT)}::{self.index}"

    def load(self) -> Callable[[str], bool]:
        namespace: dict = {}
        exec(compile(self.source, self.id, "exec"), namespace)
        return namespace["grade_exercise"]


def graders(notebook: Path) -> List[Grader]:
    """Extract every `grade_exercise` definition from a notebook, in order."""
    found: List[Grader] = []
    for source in code_cells(notebook):
        if "def grade_exercise" not in source:
            continue
        for node in ast.parse(source).body:
            if isinstance(node, ast.FunctionDef) and node.name == "grade_exercise":
                segment = ast.get_source_segment(source, node)
                assert segment is not None
                found.append(
                    Grader(
                        notebook=notebook,
                        index=len(found),
                        source="import re\n\n" + segment,
                    )
                )
    return found


def all_graders() -> List[Grader]:
    return [grader for path in notebook_paths() for grader in graders(path)]


def hint_references(notebook: Path) -> List[str]:
    """Names the notebook expects the hints module to provide."""
    names: List[str] = []
    for source in code_cells(notebook):
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.ImportFrom) and node.module in ("hints", "utils.hints"):
                names.extend(alias.name for alias in node.names)
            elif (
                isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and node.value.id == "hints"
            ):
                names.append(node.attr)
    return names
