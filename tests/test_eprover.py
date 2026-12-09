import subprocess
from importlib.metadata import version

from eprover import eprover_path


expected_version = version("kdrag-eprover")
reported_version = subprocess.check_output([eprover_path, "--version"], text=True)
assert reported_version.startswith(f"E {expected_version}-ho "), reported_version

problem = """\
fof(fact, axiom, p(a)).
fof(goal, conjecture, p(a)).
"""

result = subprocess.run(
    [eprover_path, "--auto", "-"],
    input=problem,
    text=True,
    capture_output=True,
)

assert result.returncode == 0, result.stderr
assert "SZS status Theorem" in result.stdout, result.stdout
