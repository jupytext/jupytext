"""Find kernel specifications for a given language"""

import os
import sys

from .languages import same_language
from .reraise import reraise

try:
    # I prefer not to take a dependency on jupyter_client
    from jupyter_client.kernelspec import find_kernel_specs, get_kernel_spec
except ImportError as err:
    find_kernel_specs = reraise(err)
    get_kernel_spec = reraise(err)


def set_kernelspec_from_language(notebook):
    """Set the kernel specification based on the 'main_language' metadata"""
    language = notebook.metadata.get("jupytext", {}).get("main_language")
    if "kernelspec" not in notebook.metadata and language:
        try:
            kernelspec = kernelspec_from_language(language)
        except ValueError:
            return
        notebook.metadata["kernelspec"] = kernelspec
        notebook.metadata.get("jupytext", {}).pop("main_language")


def kernelspec_from_language(language):
    """Return the python kernel that matches the current env, or the first kernel that matches the given language"""
    if language == "python":
        major, minor = sys.version_info[:2]
        python_commands = {"python", f"python{major}", f"python{major}.{minor}"}
        fallback = None
        for name in find_kernel_specs():
            kernel_specs = get_kernel_spec(name)
            argv = kernel_specs.argv
            if kernel_specs.language != language or not argv:
                continue
            spec = {"name": name, "language": language, "display_name": kernel_specs.display_name}
            if argv[0] in python_commands:
                # jupyter_client replaces these commands with sys.executable. Only accept
                # direct launches, as wrappers like nb_conda_kernels can switch environments.
                if fallback is None and argv[1:3] in (["-m", "ipykernel_launcher"], ["-m", "ipykernel"]):
                    fallback = spec
            elif os.path.isfile(argv[0]) and os.path.samefile(argv[0], sys.executable):
                return spec
        if fallback is not None:
            return fallback
        raise ValueError(
            f"No kernel found that matches the current python executable {sys.executable}\n"
            + "Install one with 'python -m ipykernel install --name kernel_name [--user]'"
        )

    for name in find_kernel_specs():
        kernel_specs = get_kernel_spec(name)
        if same_language(kernel_specs.language, language):
            return {
                "name": name,
                "language": language,
                "display_name": kernel_specs.display_name,
            }

    raise ValueError(f"No kernel found for the language {language}")
