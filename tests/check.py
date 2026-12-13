"""Readable test report for students: `make check` (or `make check GROUP=EX-2`).

    python3 tests/check.py tests/*.yaml            # every level, every exercise
    python3 tests/check.py tests/2-*.yaml          # one level
    python3 tests/check.py tests/*.yaml EX-2       # the groups named "EX-2 ..."
    python3 tests/check.py tests/*.yaml EX-2 --all

Prints one line per test, grouped by file (level) and exercise, then explains the
first failed test only (or every one with --all): the command that replays
it, the expected line, the closest line the program printed and the column
where they start to differ.
"""

import difflib
import os
import re
import signal
import sys

from baygon.core.models import CaseModel
from baygon.matchers import (
    InvalidContains,
    InvalidEquals,
    InvalidExitStatus,
    InvalidRegex,
)

from points import WALL_SECONDS, run_files, split_arguments

CLOSE_ENOUGH = 0.5
TAIL_LINES = 8
RULE = "─" * 72

COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ


def paint(text, code):
    return f"\033[{code}m{text}\033[0m" if COLOR else text


def green(text):
    return paint(text, "32")


def red(text):
    return paint(text, "31")


def bold(text):
    return paint(text, "1")


def dim(text):
    return paint(text, "2")


def tree_paths(nodes, parents=()):
    """Map the id of every test to the names of the groups that contain it."""
    paths = {}
    for node in nodes:
        if isinstance(node, CaseModel):
            paths[node.id] = parents
        else:
            paths.update(tree_paths(node.tests, (*parents, node.name)))
    return paths


def printf_literal(stdin, args=(), executable=None):
    """The stdin of a test as a printf argument, to replay it in a shell.

    A test run by a shell (`executable: /bin/sh`, `args: [-c, script]`)
    launches the program itself: its replay is the script.
    """
    if executable and executable.endswith("sh") and args and args[0] == "-c":
        return args[1]
    text = (stdin or "").replace("\\", "\\\\").replace("%", "%%")
    text = text.replace("'", "'\\''").replace("\n", "\\n")
    arguments = "".join(f" {argument}" for argument in args or ())
    return f"printf '{text}' | ./app{arguments}"


def readable_pattern(pattern):
    """The line a simple regex of a test file stands for, as a student reads it."""
    text = pattern.replace("(?m)", "").strip("^$")
    text = re.sub(r"\\s[+*]", " ", text)
    return re.sub(r"\\(.)", r"\1", text).strip()


def candidates(line):
    """A line, and what follows each ': ' in it.

    The input is redirected, so an answer is printed on the same line as the
    prompt that precedes it: "Measure [..] : Count   :  4".
    """
    yield "", line
    for match in re.finditer(r": ", line):
        yield line[: match.end()], line[match.end():]


def closest_line(expected, output):
    """The (prompt, line) pair printed that resembles the expected line most."""
    target = expected.strip()
    scored = [
        (difflib.SequenceMatcher(None, target, text.strip()).ratio(), prefix, text)
        for line in output.splitlines() if line.strip()
        for prefix, text in candidates(line) if text.strip()
    ]
    if not scored:
        return None
    ratio, prefix, text = max(scored, key=lambda item: item[0])
    return (prefix, text) if ratio >= CLOSE_ENOUGH else None


def first_difference(expected, got):
    for column, (a, b) in enumerate(zip(expected, got)):
        if a != b:
            return column
    return min(len(expected), len(got))


SHOWN_TAILS = set()


def show_tail(output, stream):
    """The end of an output, once per failed test."""
    if (stream, output) in SHOWN_TAILS:
        print(f"    (voir la fin de {stream} ci-dessus)")
        return
    SHOWN_TAILS.add((stream, output))
    lines = output.rstrip("\n").splitlines()
    if not lines:
        print(f"    {stream} est vide : le programme n'a rien affiché.")
        return
    print(f"    Fin de {stream} ({min(len(lines), TAIL_LINES)} dernières lignes) :")
    for line in lines[-TAIL_LINES:]:
        print(f"      {dim('|')} {line}")


def explain_missing(expected, output, stream, aligned):
    """Expected text absent: show the closest line and where it diverges."""
    print(f"  {red('✗')} Ligne attendue dans {stream} :")
    print(f"      {bold(expected)}")
    closest = closest_line(expected, output)
    if closest is None:
        print("    Aucune ligne ressemblante n'a été affichée.")
        show_tail(output, stream)
        return
    prefix, got = closest
    # A pattern with leading \s+ means an aligned column: compare the text.
    shown = got.lstrip() if aligned else got
    print("    Ligne la plus proche obtenue :")
    print(f"      {shown}")
    column = first_difference(expected, shown)
    print(f"      {' ' * column}{red('^')} première différence (colonne {column + 1})")
    if prefix:
        prompt = prefix.strip()[:-1].split(": ")[-1].strip() + " :"
        print(dim(f"    (affichée sur la même ligne que l'invite « {prompt} »)"))
    if expected.split() == shown.split():
        print("    Les deux lignes ne diffèrent que par les espaces (· = espace) :")
        print(f"      attendu : {expected.replace(' ', '·')}")
        print(f"      obtenu  : {shown.replace(' ', '·')}")
    if aligned:
        print(dim("    (la ligne attendue peut commencer par des espaces d'alignement)"))


def explain_issue(issue, command):
    stream = issue.on if issue.on in ("stdout", "stderr") else "la sortie"
    if isinstance(issue, InvalidExitStatus):
        # Baygon stores the expected status in `value`, the actual one in `expected`.
        expected = issue.value
        status = command.exit_status if command else issue.expected
        if status in (-signal.SIGKILL, -signal.SIGXCPU, 128 + signal.SIGKILL):
            print(f"  {red('✗')} Le programme ne s'est pas terminé en {WALL_SECONDS} s :"
                  " boucle infinie probable.")
            print("    Pistes : fin d'entrée (EOF) non traitée, ou tampon pas vidé"
                  " après une saisie invalide.")
        elif status == -signal.SIGXFSZ:
            print(f"  {red('✗')} Le programme affiche sans fin (sortie arrêtée à 1 Mo) :"
                  " boucle infinie.")
            print("    Pistes : fin d'entrée (EOF) non traitée, ou tampon pas vidé"
                  " après une saisie invalide.")
        elif status in (-signal.SIGSEGV, 128 + signal.SIGSEGV):
            print(f"  {red('✗')} Le programme a planté (erreur de segmentation) :"
                  " accès par un pointeur invalide.")
            print("    Pistes : & oublié à l'appel (scanf, min_max_position…), pointeur non initialisé.")
        else:
            print(f"  {red('✗')} Code de sortie attendu : {expected}, obtenu : {status}.")
        if command and command.stderr.strip():
            show_tail(command.stderr, "stderr")
        return
    value = str(issue.value)
    if isinstance(issue, InvalidContains) and issue.expected in value:
        print(f"  {red('✗')} {stream} ne doit pas contenir :")
        print(f"      {bold(issue.expected)}")
        for line in value.splitlines():
            if issue.expected in line:
                print(f"    trouvé dans la ligne : {line}")
                break
        return
    if isinstance(issue, InvalidContains):
        explain_missing(issue.expected, value, stream, aligned=False)
    elif isinstance(issue, InvalidRegex) and issue.expected.startswith("(?s)"):
        # A pattern over several lines checks a property of the whole output
        # (two identical runs, for instance), not one line: no closest line.
        print(f"  {red('✗')} La sortie n'a pas la propriété vérifiée par ce test (voir son titre).")
        show_tail(value, stream)
    elif isinstance(issue, InvalidRegex):
        aligned = "^\\s+" in issue.expected
        explain_missing(readable_pattern(issue.expected), value, stream, aligned)
    elif isinstance(issue, InvalidEquals):
        explain_missing(str(issue.expected), value, stream, aligned=False)
    else:
        print(f"  {red('✗')} {issue}")


def explain(result, parents):
    case = result.case
    where = " › ".join((*parents, case.name))
    command = result.commands[-1] if result.commands else None
    SHOWN_TAILS.clear()
    print(RULE)
    print(bold(f"Échec : {where}"))
    print()
    print("  Pour le rejouer vous-même :")
    print(f"      {printf_literal(case.stdin, case.args, case.executable)}")
    print(dim("  (entrée redirigée : les valeurs saisies n'apparaissent pas dans la sortie)"))
    print()
    for issue in result.issues:
        explain_issue(issue, command)
        print()


def main(arguments, show_all=False):
    paths, prefix = split_arguments(arguments)
    every_path = {}
    cases = []
    earned = total = 0
    for path, tests, report in run_files(paths, prefix):
        paths_here = tree_paths(tests)
        level = (report.suite.name or path).split(" — ")[0]
        print()
        print(bold(f"━━ {report.suite.name or path}"))
        print(dim(f"   {path}"))
        by_group = {}
        for result in report.cases:
            every_path[id(result)] = (level, *paths_here[result.case.id])
            by_group.setdefault(paths_here[result.case.id][0], []).append(result)
        for group in tests:
            results = by_group.get(group.name, [])
            group_earned = sum(r.points_earned or 0 for r in results)
            group_total = sum(r.case.points or 0 for r in results)
            print(f"   {group.name.ljust(61)} {group_earned:g}/{group_total:g}")
            for result in results:
                mark = green("✓") if result.status == "passed" else red("✗")
                print(f"     {mark} {result.case.name}")
        cases.extend(report.cases)
        earned += report.points_earned
        total += report.points_total

    failed = [r for r in cases if r.status != "passed"]
    print()
    print(bold(f"Total : {earned:g}/{total:g} points,"
               f" {len(cases) - len(failed)}/{len(cases)} tests réussis"))
    if not failed:
        print(green("Tous les tests passent."))
        return
    print()
    shown = failed if show_all else failed[:1]
    for result in shown:
        explain(result, every_path[id(result)])
    if len(shown) < len(failed):
        print(dim(f"{len(failed) - len(shown)} autre(s) échec(s) :"
                  " corrigez celui-ci, puis relancez `make check`"
                  " (ou `make check ALL=1` pour tous les détails)."))


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if a != "--all"], show_all="--all" in sys.argv[1:])
