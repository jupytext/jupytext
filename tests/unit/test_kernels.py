import sys

import pytest
from jupyter_client.kernelspec import KernelSpec

from jupytext import kernels


@pytest.fixture
def specs(monkeypatch):
    specs = {}
    monkeypatch.setattr(kernels, "find_kernel_specs", lambda: specs)
    monkeypatch.setattr(kernels, "get_kernel_spec", specs.__getitem__)
    return specs


@pytest.mark.parametrize("cmd", ["python", "python3", f"python3.{sys.version_info.minor}"])
def test_python_kernel_with_bare_command(specs, cmd):
    specs["other"] = KernelSpec(
        language="python",
        argv=["python", "-m", "nb_conda_kernels.runner", "/base", "/other", "python", "-m", "ipykernel_launcher"],
    )
    specs["python3"] = KernelSpec(
        language="python", display_name="Python 3", argv=[cmd, "-m", "ipykernel_launcher", "-f", "{connection_file}"]
    )

    assert kernels.kernelspec_from_language("python") == {
        "name": "python3",
        "language": "python",
        "display_name": "Python 3",
    }


def test_prefer_explicit_python_executable(specs):
    specs["generic"] = KernelSpec(language="python", argv=["python", "-m", "ipykernel_launcher"])
    specs["current"] = KernelSpec(language="python", argv=[sys.executable, "-m", "ipykernel_launcher"])

    assert kernels.kernelspec_from_language("python")["name"] == "current"


def test_ignore_different_python_version(specs):
    cmd = f"python3.{sys.version_info.minor + 1}"
    specs["other"] = KernelSpec(language="python", argv=[cmd, "-m", "ipykernel_launcher"])

    with pytest.raises(ValueError, match="No kernel found"):
        kernels.kernelspec_from_language("python")


def test_first_direct_python_kernel(specs):
    specs["other"] = KernelSpec(language="julia", argv=["python", "-m", "ipykernel"])
    specs["first"] = KernelSpec(language="python", argv=["python", "-m", "ipykernel"])
    specs["second"] = KernelSpec(language="python", argv=["python", "-m", "ipykernel_launcher"])

    assert kernels.kernelspec_from_language("python")["name"] == "first"
