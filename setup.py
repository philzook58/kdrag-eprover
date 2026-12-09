import os
import subprocess
import sysconfig
from pathlib import Path

from setuptools import Distribution, setup
from setuptools.command.bdist_wheel import bdist_wheel as _bdist_wheel
from setuptools.command.build_py import build_py as _build_py

EPROVER_REF = "E-3.5.15"


def get_eprover_binary():
    if binary := os.environ.get("EPROVER_BINARY"):
        return Path(binary)

    source = Path(f"build/eprover-source-{EPROVER_REF}").resolve()
    if not source.exists():
        subprocess.run(
            [
                "git",
                "clone",
                "--depth=1",
                f"--branch={EPROVER_REF}",
                "https://github.com/eprover/eprover.git",
                str(source),
            ],
            check=True,
        )
    subprocess.run(["./configure", "--enable-ho"], cwd=source, check=True)
    subprocess.run(["make"], cwd=source, check=True)
    binary = source / "PROVER/eprover-ho"
    subprocess.run(["strip", str(binary)], check=True)
    return binary


class BinaryDistribution(Distribution):
    def has_ext_modules(self):
        return True


class build_py(_build_py):
    def run(self):
        super().run()
        binary = get_eprover_binary()
        for source, name in ((binary, "eprover-ho"), (binary.parent.parent / "COPYING", "COPYING")):
            target = Path(self.build_lib, "eprover", name)
            self.mkpath(str(target.parent))
            self.copy_file(str(source), str(target))
        Path(self.build_lib, "eprover", "eprover-ho").chmod(0o755)


class bdist_wheel(_bdist_wheel):
    def finalize_options(self):
        super().finalize_options()
        self.root_is_pure = False

    def get_tag(self):
        platform = os.environ.get("EPROVER_WHEEL_TAG")
        platform = platform or sysconfig.get_platform().replace("-", "_").replace(".", "_")
        return "py3", "none", platform


setup(
    distclass=BinaryDistribution,
    cmdclass={"build_py": build_py, "bdist_wheel": bdist_wheel},
)
