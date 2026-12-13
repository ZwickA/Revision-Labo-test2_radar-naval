"""Print `n/m`, the points earned over the points at stake, for the Baygon
tests of one group of one or several test files: the grading checks of
criteria.yml. A group may be split over several files (one per level).

    python3 tests/points.py tests/*.yaml EX-2   # the groups named "EX-2 ..."
    python3 tests/points.py tests/*.yaml        # every test
    python3 tests/points.py t.yaml CDC-2        # a single file

Each test is listed with its result; the last line is the fraction.
"""

import resource
import signal
import subprocess
import sys
import tempfile
from dataclasses import replace

from baygon import BaygonRunner, Executable, SuiteLoader
from baygon.executable import Outputs

WALL_SECONDS = 10
CPU_SECONDS = 5
OUTPUT_BYTES = 1024 * 1024
ISSUE_CHARS = 300


def limit_resources():
    """Bound the CPU time and the size of the files the tested program writes."""
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_SECONDS, CPU_SECONDS))
    resource.setrlimit(resource.RLIMIT_FSIZE, (OUTPUT_BYTES, OUTPUT_BYTES))


class BoundedExecutable(Executable):
    """Baygon's executable, with a time limit and capped outputs.

    A program that loops on the menu at the end of its input prints without
    end: Baygon would wait for it and keep all of its output in memory. Here
    the outputs go to files the system caps, so that the program is stopped
    and its test fails, alone.
    """

    def run(self, *args, stdin=None, env=None, hook=None):
        cmd = [self.filename, *[str(arg) for arg in args]]
        data = (stdin or "").encode(self.encoding)
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            try:
                status = subprocess.run(
                    cmd,
                    input=data,
                    stdout=out,
                    stderr=err,
                    env=env,
                    timeout=WALL_SECONDS,
                    preexec_fn=limit_resources,
                    check=False,
                ).returncode
            except subprocess.TimeoutExpired:
                status = -signal.SIGKILL
            out.seek(0)
            err.seek(0)
            stdout = out.read().decode(self.encoding, errors="replace")
            stderr = err.read().decode(self.encoding, errors="replace")
        if callable(hook):
            hook(cmd=cmd, stdin=data, stdout=stdout, stderr=stderr, exit_status=status)
        return Outputs(status, stdout, stderr)


def run_files(paths, prefix=""):
    """Run the groups named `prefix...` of every file; yield (suite, report)."""
    found = False
    for path in paths:
        context = SuiteLoader().load(path=path)
        tests = tuple(t for t in context.model.tests if t.name.startswith(prefix))
        if not tests:
            continue
        found = True
        runner = BaygonRunner(
            replace(context.model, tests=tests),
            base_dir=context.base_dir,
            executable_factory=BoundedExecutable,
        )
        yield path, tests, runner.run()
    if not found:
        sys.exit(f"{' '.join(paths)}: no test named '{prefix}...'")


def split_arguments(arguments):
    """Test files (.yaml, .yml) and the optional group prefix."""
    paths = [a for a in arguments if a.endswith((".yaml", ".yml"))]
    others = [a for a in arguments if a not in paths]
    return paths, (others[0] if others else "")


def main(arguments):
    paths, prefix = split_arguments(arguments)
    earned = total = 0
    for _, _, report in run_files(paths, prefix):
        for result in report.cases:
            case = result.case
            print(
                f"{result.status.upper():6}  "
                f"{result.points_earned or 0:g}/{case.points or 0:g}  {case.name}"
            )
            for issue in result.issues:
                print(f"        {' '.join(str(issue).split())[:ISSUE_CHARS]}")
        earned += report.points_earned
        total += report.points_total
    print(f"{earned:g}/{total:g}")


if __name__ == "__main__":
    main(sys.argv[1:])
