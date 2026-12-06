import jupytext

from .combine import combine_inputs_with_outputs
from .compare import compare
from .formats import check_file_version, long_form_multiple_formats
from .paired_paths import check_pairing_path_containment, find_base_path_and_format, full_path, separator
from .pairs import PairedFilesDiffer


async def read_pair(inputs, outputs, read_one_file, must_match=False):
    """Read a notebook given its inputs and outputs path and formats"""
    if not outputs.path or outputs.path == inputs.path:
        return await read_one_file(inputs.path, inputs.fmt)

    notebook = await read_one_file(inputs.path, inputs.fmt)
    check_file_version(notebook, inputs.path, outputs.path)

    notebook_with_outputs = await read_one_file(outputs.path, outputs.fmt)

    if must_match:
        in_text = jupytext.writes(notebook, inputs.fmt)
        out_text = jupytext.writes(notebook_with_outputs, inputs.fmt)
        diff = compare(out_text, in_text, outputs.path, inputs.path, return_diff=True)
        if diff:
            raise PairedFilesDiffer(diff)

    notebook = combine_inputs_with_outputs(notebook, notebook_with_outputs, fmt=inputs.fmt)

    return notebook


async def write_pair(path, formats, write_one_file, *, pairing_root=None):
    """
    Call the function 'write_one_file' on each of the paired path/formats
    """
    formats = long_form_multiple_formats(formats)
    base, _ = find_base_path_and_format(path, formats)
    sep = separator(path)
    destinations = [(full_path(base, fmt, sep=sep), fmt) for fmt in reversed(formats)]
    if pairing_root is not None:
        check_pairing_path_containment((alt_path for alt_path, _ in destinations), pairing_root)

    # Save as ipynb first
    return_value = None
    value = None
    ipynb_changed = False
    for alt_path, fmt in destinations:
        if fmt["extension"] != ".ipynb":
            continue

        value = await write_one_file(alt_path, fmt)
        ipynb_changed = ipynb_changed or value.get("modified", False)
        if alt_path == path:
            return_value = value

    # And then to the other formats, in reverse order so that
    # the first format is the most recent
    for alt_path, fmt in destinations:
        if fmt["extension"] == ".ipynb":
            continue

        if ipynb_changed:
            value = await write_one_file(alt_path, fmt, force_update_timestamp=True)
        else:
            # in the contents manager the write_one_file always writes anyway
            value = await write_one_file(alt_path, fmt)
        if alt_path == path:
            return_value = value

    # Update modified timestamp to match that of the pair #207
    if isinstance(return_value, dict) and "last_modified" in return_value:
        return_value["last_modified"] = value["last_modified"]

    return return_value
