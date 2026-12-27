import pytest
from nbformat.v4.nbbase import new_code_cell, new_markdown_cell, new_notebook

import jupytext
from jupytext.compare import compare, compare_notebooks


def test_hide_code_tag(
    no_jupytext_version_number,
    nb=new_notebook(
        metadata={"jupytext": {"main_language": "matlab"}},
        cells=[new_code_cell("1 + 1", metadata={"tags": ["hide_code"]})],
    ),
    text="""% %% tags=["hide_code"]
1 + 1
""",
):
    text2 = jupytext.writes(nb, "m")
    compare(text2, text)
    nb2 = jupytext.reads(text, "m")
    compare_notebooks(nb2, nb)


def test_hide_code_tag_percent_format(
    no_jupytext_version_number,
    nb=new_notebook(
        metadata={"jupytext": {"main_language": "matlab"}},
        cells=[new_code_cell("1 + 1", metadata={"tags": ["hide_code"]})],
    ),
    text="""% %% tags=["hide_code"]
1 + 1
""",
):
    text2 = jupytext.writes(nb, "m:percent")
    compare(text2, text)
    nb2 = jupytext.reads(text, "m:percent")
    compare_notebooks(nb2, nb)


@pytest.mark.parametrize("fmt", ["m:percent", "m:light", "md", "Rmd"])
@pytest.mark.parametrize("source", ["%%\nx = 1;", "%% Load data\nx = 1;"])
def test_matlab_section_marker_is_kept_in_code_cell(fmt, source):
    nb = new_notebook(
        cells=[new_code_cell(source)],
        metadata={"kernelspec": {"name": "matlab", "language": "matlab", "display_name": "MATLAB"}},
    )
    text = jupytext.writes(nb, fmt)
    compare_notebooks(jupytext.reads(text, fmt), nb, fmt)


@pytest.mark.parametrize("fmt", ["py:light", "md", "Rmd"])
@pytest.mark.parametrize("source", ["%%", "%% A LaTeX comment\ntext"])
def test_double_percent_line_is_kept_in_markdown_cell(fmt, source):
    nb = new_notebook(cells=[new_markdown_cell(source)])
    text = jupytext.writes(nb, fmt)
    compare_notebooks(jupytext.reads(text, fmt), nb, fmt)


@pytest.mark.parametrize("metadata", [{"tags": ["active-ipynb"]}, {"active": "ipynb"}, {"active": ""}])
def test_inactive_cell_with_double_percent_line_is_not_split(metadata):
    nb = new_notebook(
        cells=[new_code_cell("%% Load data\nx = 1;", metadata=metadata)],
        metadata={"kernelspec": {"name": "matlab", "language": "matlab", "display_name": "MATLAB"}},
    )
    text = jupytext.writes(nb, "m:percent")
    assert len(jupytext.reads(text, "m:percent").cells) == 1


def test_other_language_cell_with_double_percent_line_is_not_split():
    nb = new_notebook(
        cells=[new_code_cell("%% Load data\nx = 1", metadata={"language": "julia"})],
        metadata={"kernelspec": {"name": "matlab", "language": "matlab", "display_name": "MATLAB"}},
    )
    text = jupytext.writes(nb, "m:percent")
    assert len(jupytext.reads(text, "m:percent").cells) == 1
