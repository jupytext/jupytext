from io import StringIO
from pathlib import Path

import nbformat
from nbformat.v4.nbbase import new_markdown_cell, new_notebook

import jupytext
from jupytext.compare import compare, compare_notebooks


def test_simple_hook(tmpdir):
    nb_file = str(tmpdir.join("notebook.ipynb"))
    md_file = str(tmpdir.join("notebook.md"))
    nbformat.write(new_notebook(cells=[new_markdown_cell("Some text")]), nb_file)

    nb = jupytext.read(nb_file)
    jupytext.write(nb, md_file)

    with open(md_file) as fp:
        text = fp.read()

    assert "Some text" in text.splitlines()


def test_simple_hook_with_explicit_format(tmpdir):
    nb_file = str(tmpdir.join("notebook.ipynb"))
    py_file = str(tmpdir.join("notebook.py"))
    nbformat.write(new_notebook(cells=[new_markdown_cell("Some text")]), nb_file)

    nb = jupytext.read(nb_file)
    jupytext.write(nb, py_file, fmt="py:percent")

    with open(py_file) as fp:
        text = fp.read()

    assert "# %% [markdown]" in text.splitlines()
    assert "# Some text" in text.splitlines()


def test_no_error_on_path_object(tmpdir):
    nb_file = Path(str(tmpdir.join("notebook.ipynb")))
    md_file = nb_file.with_suffix(".md")
    nbformat.write(new_notebook(cells=[new_markdown_cell("Some text")]), str(nb_file))

    nb = jupytext.read(nb_file)
    jupytext.write(nb, md_file)


def test_read_markdown_from_named_stream(tmp_path):
    path = tmp_path / "notebook.md"
    path.write_text("Some text", encoding="utf-8")
    with path.open(encoding="utf-8") as stream:
        notebook = jupytext.read(stream)

    assert [(cell.cell_type, cell.source) for cell in notebook.cells] == [("markdown", "Some text")]


def test_explicit_format_overrides_stream_name(tmp_path):
    path = tmp_path / "notebook.md"
    path.write_text("1 + 1", encoding="utf-8")
    with path.open(encoding="utf-8") as stream:
        notebook = jupytext.read(stream, fmt="py")

    assert [(cell.cell_type, cell.source) for cell in notebook.cells] == [("code", "1 + 1")]


def test_read_ipynb_from_stream():
    def stream():
        return StringIO(
            """{
 "cells": [
  {
   "cell_type": "code",
   "metadata": {},
   "source": [
    "1 + 1"
   ],
    "outputs": [],
    "execution_count": null
  }
 ],
 "metadata": {},
 "nbformat": 4,
 "nbformat_minor": 4
}
"""
        )

    nb = jupytext.read(stream())
    nb2 = jupytext.read(stream(), fmt="ipynb")
    compare(nb2, nb)


def test_read_py_percent_from_stream():
    def stream():
        return StringIO(
            """# %%
1 + 1
"""
        )

    nb = jupytext.read(stream())
    nb2 = jupytext.read(stream(), fmt="py:percent")
    compare_notebooks(nb2, nb)
