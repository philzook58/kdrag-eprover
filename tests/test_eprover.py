import subprocess

from eprover import eprover_path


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
