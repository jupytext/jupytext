import time

import pytest
from nbformat.v4.nbbase import new_code_cell, new_markdown_cell, new_notebook, new_raw_cell

from jupytext import reads, writes
from jupytext.cli import jupytext


def test_set_cell_markers_cli(tmpdir, cwd_tmpdir):
    tmpdir.join("test.py").write("# %% [markdown]\n# A Markdown cell\n")
    jupytext(["--format-options", 'cell_markers="""', "test.py"])
    py = tmpdir.join("test.py").read()
    assert py.endswith('# %% [markdown]\n"""\nA Markdown cell\n"""\n')


def test_add_cell_to_script_with_cell_markers(
    no_jupytext_version_number,
    py='''# ---
# jupyter:
#   jupytext:
#     formats: py:percent
#     cell_markers: '"""'
# ---
''',
):
    nb = reads(py, fmt="py:percent")
    nb.cells = [new_raw_cell("A raw cell")]
    py2 = writes(nb, fmt="py:percent")
    assert py2.endswith(
        '''# %% [raw]
"""
A raw cell
"""
'''
    )


def test_endofcell_option_is_matched_literally():
    """The endofcell option is read from the text file, so '# aa' below is not an end of cell marker"""
    py = '# + endofcell="a+"\n1 + 1\n\n# aa\n\n2 + 2\n'

    nb = reads(py, fmt="py:light")

    assert len(nb.cells) == 1


def test_endofcell_option_does_not_backtrack():
    py = '# + endofcell="(a+)+b"\n1 + 1\n\n# ' + "a" * 28 + "X\n"

    start = time.perf_counter()
    reads(py, fmt="py:light")
    assert time.perf_counter() - start < 2


def test_cell_markers_are_matched_literally(
    no_jupytext_version_number,
    py="""# ---
# jupyter:
#   jupytext:
#     cell_markers: a+,b+
#     text_representation:
#       extension: .py
#       format_name: light
# ---

# aa
1 + 1
""",
):
    nb = reads(py, fmt="py")

    assert len(nb.cells) == 1
    assert nb.cells[0].source == "# aa\n1 + 1"


def test_cell_markers_do_not_backtrack_when_writing():
    nb = new_notebook(
        cells=[new_code_cell("#" + "a" * 28 + "X\n\npass")],
        metadata={"jupytext": {"cell_markers": "(a+)+b,(a+)+b", "main_language": "python"}},
    )

    start = time.perf_counter()
    writes(nb, fmt="py:light")
    assert time.perf_counter() - start < 2


def test_cell_markers_with_block_comment_language():
    """The OCaml comment '(*' is not a regular expression either"""
    nb = new_notebook(
        cells=[new_code_cell("(* a comment *)\n\nlet x = 1")],
        metadata={"jupytext": {"cell_markers": "region,endregion", "main_language": "ocaml"}},
    )

    assert "let x = 1" in writes(nb, fmt="ml:light")


@pytest.mark.parametrize(
    "ext,prefix,suffix",
    [("sas", "/*", "*/"), ("mac", "/*", "*/"), ("jenner", "/*", "*/"), ("ml", "(*", "*)"), ("wolfram", "(*", "*)")],
)
def test_light_block_comments(no_jupytext_version_number, ext, prefix, suffix):
    """#1049. Close both block comments around a cell containing blank lines."""
    fmt = f"{ext}:light"
    cells = [new_code_cell("\nx;\n\ny;"), new_code_cell("z;")]
    script = writes(new_notebook(cells=cells), fmt)
    assert script == f"{prefix} + {suffix}\n\nx;\n\ny;\n{prefix} - {suffix}\n\nz;\n"
    restored = reads(script, fmt)
    assert [c.source for c in restored.cells] == [c.source for c in cells]
    assert writes(restored, fmt) == script


@pytest.mark.parametrize("start,end", [("region", "endregion"), ("{{{", "}}}")])
def test_light_block_folding_markers(start, end):
    script = f"(* {start} Title *)\na\n\nb\n(* {end} *)\n\n(* {end} *)\n"
    nb = reads(script, "ml")
    assert [c.source for c in nb.cells] == ["a\n\nb", f"(* {end} *)"]
    assert nb.cells[0].metadata == {"title": "Title"}
    assert writes(nb, "ml") == script


@pytest.mark.parametrize("fmt", ["sas:light", "sas:nomarker"])
def test_light_preserves_literal_final_comment(fmt):
    script = "run;\n/* - */\n"
    assert writes(reads(script, fmt), fmt) == script


@pytest.mark.parametrize("start,end", [("+", "-"), ("region", "endregion")])
def test_light_legacy_marker_with_literal_end(start, end):
    fmt = {"extension": ".sas", "format_name": "light", "cell_markers": f"{start},{end}"}
    source = f"x;\n\n/* {end} */\ny;"
    nb = reads(f"/* {start}\n{source}\n/* {end}\n\nz;\n", fmt)
    assert [c.source for c in nb.cells] == [source, "z;"]
    script = writes(nb, fmt)
    assert f'/* {start} endofcell="{end}-" */' in script
    assert [c.source for c in reads(script, fmt).cells] == [source, "z;"]


@pytest.mark.parametrize("markers", ["+,-", "+*/,-*/"])
def test_light_closed_markers_and_whitespace(markers):
    fmt = {"extension": ".sas", "format_name": "light", "cell_markers": markers}
    nb = reads('/*+ tags=["a"]*/  \nx;\n\nx;\n/*-*/\t\n\ny;\n', fmt)
    assert [c.source for c in nb.cells] == ["x;\n\nx;", "y;"]
    assert nb.cells[0].metadata == {"tags": ["a"]}
    assert writes(nb, fmt) == '/* + tags=["a"] */\nx;\n\nx;\n/* - */\n\ny;\n'


@pytest.mark.parametrize("markers", ["+*/,-*/", "+ */,-", "region, endregion */", "*/,-*/", "+*/,*/"])
def test_light_markers_from_older_writers(markers):
    start, end = markers.split(",")
    fmt = {"extension": ".sas", "format_name": "light", "cell_markers": markers}
    old = f'/* {start} tags=["a"]\n\nx;\n\ny;\n/* {end}\n\nz;\n'
    nb = reads(old, fmt)
    assert [c.source for c in nb.cells] == ["\nx;\n\ny;", "z;"]
    assert nb.cells[0].metadata == {"tags": ["a"]}
    nb.cells.insert(0, new_markdown_cell("Notes"))
    nb.cells.append(new_code_cell("/* */"))
    script = writes(nb, {**fmt, "notebook_metadata_filter": "all"})
    assert "cell_markers:" in script
    for line in script.splitlines():
        if line.startswith("/*"):
            assert line.endswith("*/") and line.count("*/") == 1
    restored = reads(script, "sas")
    assert [(c.cell_type, c.source, c.metadata) for c in restored.cells] == [
        (c.cell_type, c.source, c.metadata) for c in nb.cells
    ]


@pytest.mark.parametrize("markers", ["region,endregion", "--,-"])
def test_light_literal_end_on_first_line(markers):
    fmt = {"extension": ".sas", "format_name": "light", "cell_markers": markers}
    source = f"/* {markers.split(',')[1]} */\nx;\n\ny;"
    script = writes(new_notebook(cells=[new_code_cell(source)]), fmt)
    assert [c.source for c in reads(script, fmt).cells] == [source]


@pytest.mark.parametrize("json_metadata", [False, True])
@pytest.mark.parametrize("title", ["x = y", "Result {n}", "Comment */"])
def test_light_literal_end_with_metadata(json_metadata, title):
    fmt = {"extension": ".sas", "format_name": "light", "cell_metadata_json": json_metadata}
    source = "\nx;\n/* - */\ny;"
    cell = new_code_cell(source, metadata={"title": title, "tags": ["a"], "custom": {"value": 1}})
    script = writes(new_notebook(cells=[cell]), fmt)
    assert all(line.count("*/") == 1 for line in script.splitlines() if line.startswith("/*"))
    restored = reads(script, fmt)
    assert [c.source for c in restored.cells] == [source]
    assert restored.cells[0].metadata == {**cell.metadata, "endofcell": "--"}


@pytest.mark.parametrize("source", ["\n/*-\ncomment\n*/\nx;", "\n/* -\ncomment\n*/\nx;", "\n", "x;\n", "\nx;\n "])
def test_light_preserves_block_source_before_explicit_cell(source):
    cells = [new_code_cell(source), new_code_cell("z;", metadata={"tags": ["b"]})]
    script = writes(new_notebook(cells=cells), "sas:light")
    assert [c.source for c in reads(script, "sas:light").cells] == [source, "z;"]


def test_light_legacy_folding_uses_configured_end():
    fmt = {"extension": ".sas", "format_name": "light", "cell_markers": "region,endregion"}
    script = '/* region endofcell="other"\nx;\n/* other\n\ny;\n/* endregion\n\nz;\n'
    assert [c.source for c in reads(script, fmt).cells] == ["x;\n/* other\n\ny;", "z;"]


def test_light_headerless_markers_with_one_legacy_suffix():
    fmt = {"extension": ".sas", "format_name": "light", "cell_markers": "+ */,-", "notebook_metadata_filter": "-all"}
    old = "/* + */\n\nx;\n/* -\n\ny;\n"
    assert [c.source for c in reads(old, fmt).cells] == ["\nx;", "y;"]
    source = "\nx;\n/* -\ncomment\n*/\ny;"
    script = writes(new_notebook(cells=[new_code_cell(source)]), fmt)
    assert [c.source for c in reads(script, fmt).cells] == [source]
