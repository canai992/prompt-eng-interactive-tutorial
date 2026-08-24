"""Structural checks on the tutorial notebooks themselves."""

import ast
import json
import re

import pytest

from notebook_tools import code_cells, notebook_paths

NOTEBOOKS = notebook_paths()

API_KEY_PATTERN = re.compile(r"sk-ant-[A-Za-z0-9_\-]{8,}")


def test_notebooks_are_discovered():
    assert NOTEBOOKS


@pytest.mark.parametrize("notebook", NOTEBOOKS, ids=lambda p: p.name)
def test_notebook_is_valid_nbformat(notebook):
    document = json.loads(notebook.read_text())
    assert document["nbformat"] >= 4
    assert isinstance(document["cells"], list) and document["cells"]
    for cell in document["cells"]:
        assert cell["cell_type"] in {"code", "markdown", "raw"}
        assert isinstance(cell["source"], list)


@pytest.mark.parametrize("notebook", NOTEBOOKS, ids=lambda p: p.name)
def test_notebook_code_cells_are_valid_python(notebook):
    for index, source in enumerate(code_cells(notebook)):
        try:
            ast.parse(source)
        except SyntaxError as error:
            pytest.fail(f"code cell {index} does not parse: {error}")


@pytest.mark.parametrize("notebook", NOTEBOOKS, ids=lambda p: p.name)
def test_notebook_does_not_leak_api_keys(notebook):
    assert not API_KEY_PATTERN.search(notebook.read_text())


@pytest.mark.parametrize("notebook", NOTEBOOKS, ids=lambda p: p.name)
def test_notebook_has_no_stored_outputs_with_credentials(notebook):
    document = json.loads(notebook.read_text())
    for cell in document["cells"]:
        if cell["cell_type"] != "code":
            continue
        outputs = json.dumps(cell.get("outputs", []))
        assert not API_KEY_PATTERN.search(outputs)
