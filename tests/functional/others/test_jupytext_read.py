import pytest
from nbformat.v4 import new_code_cell, new_notebook

import jupytext
from jupytext.compare import compare_notebooks
from jupytext.jupytext import TextNotebookConverter


def test_as_version_has_appropriate_type():
    with pytest.raises(TypeError):
        jupytext.read("script.py", "py:percent")


def test_read_file_with_explicit_fmt(tmpdir):
    tmp_py = str(tmpdir.join("notebook.py"))

    with open(tmp_py, "w") as fp:
        fp.write(
            """# %%
1 + 1
"""
        )

    nb1 = jupytext.read(tmp_py)
    nb2 = jupytext.read(tmp_py, fmt="py:percent")

    compare_notebooks(nb2, nb1)


def test_reads_drops_cell_trust_from_text_notebooks(monkeypatch):
    parsed_notebook = new_notebook(cells=[new_code_cell("1 + 1", metadata={"trusted": True, "tags": ["example"]})])
    monkeypatch.setattr(TextNotebookConverter, "reads", lambda *args, **kwargs: parsed_notebook)

    notebook = jupytext.reads("1 + 1\n", fmt="py:percent")

    assert notebook.cells[0].metadata == {"tags": ["example"]}
