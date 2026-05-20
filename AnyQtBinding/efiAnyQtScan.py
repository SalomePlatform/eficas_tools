# -*- coding: utf-8 -*-
"""
efiAnyQtScan
Analyse statique légère pour détecter les usages Qt à risque
(Qt5 obsolètes, enums invalides en Qt6, patterns déconseillés).
"""
from __future__ import annotations

import re
import argparse
from pathlib import Path
from typing import Iterable, Dict, NamedTuple


# ---------------------------------------------------------------------------
# Modèle de diagnostic léger
# ---------------------------------------------------------------------------

class Hazard(NamedTuple):
    line: int | None
    pattern: str | None
    message: str


# ---------------------------------------------------------------------------
# Catalogue de patterns Qt5/Qt6 connus
# ---------------------------------------------------------------------------

_HAZARDS: Dict[str, str] = {
    r"\bQAbstractItemView\.SelectRows\b":
        "Qt6: utiliser QAbstractItemView.SelectionBehavior.SelectRows",
    r"\bQAbstractItemView\.DoubleClicked\b":
        "Qt6: utiliser QAbstractItemView.EditTrigger.DoubleClicked",
    r"\bQMessageBox\.AcceptRole\b":
        "Qt6: utiliser QMessageBox.ButtonRole.AcceptRole",
    r"\bQMessageBox\.RejectRole\b":
        "Qt6: utiliser QMessageBox.ButtonRole.RejectRole",
    r"\bQt\.SingleSelection\b":
        "Qt: SingleSelection n'est pas dans Qt, utiliser QAbstractItemView.SelectionMode",
    r"\b[a-z_]\w*\.(SingleSelection|SelectRows|DoubleClicked|NoSelection|ExtendedSelection)\b":
        "Qt6: accès à un enum via une instance interdit (utiliser la classe Enum Qt)",
    r"\bint\s*\(\s*[A-Za-z_][\w\.]*\s*\)":
        "Qt6: int(enum) non fiable, utiliser directement l'enum typé",
}


# ---------------------------------------------------------------------------
# Utilitaires fichiers
# ---------------------------------------------------------------------------

def _iter_py_files(paths):
    """Itère sur tous les .py contenus dans paths (fichiers ou répertoires)."""
    for p in paths:
        p = Path(p)
        if p.is_dir():
            for f in p.rglob("*.py"):
                yield f
        else:
            yield p


# ---------------------------------------------------------------------------
# Scan Qt6: int -> enum
# ---------------------------------------------------------------------------
def findQt6IntEnumHazards(paths):
    """Détecte des appels à risque (int passés à des APIs typées en Qt6)."""
    patterns = [
        r"\.setSelectionMode\(\s*\d+",
        r"\.setSelectionBehavior\(\s*\d+",
        r"\.setDragDropMode\(\s*\d+",
        r"\.setEditTriggers\(\s*\d+",
        r"\.setViewMode\(\s*\d+",
        r"\.setResizeMode\(\s*\d+",
        r"\.setSectionResizeMode\(\s*\d+",
        r"\.setContextMenuPolicy\(\s*\d+",
        r"\.setOrientation\(\s*\d+",
        r"\.setSortOrder\(\s*\d+",
        r"\.setTextElideMode\(\s*\d+",
        r"\bQBoxLayout\(\s*\d+",
        r"\bQFontMetrics\s*\([^)]*\)\.width\s*\(",
        r"\.fontMetrics\s*\(\)\.width\s*\(",
        r"\b\w+\s*=\s*QFontMetrics\s*\([^)]*\)\s*$",  # optionnel: détecte création fm
        r"\b\w+\.width\s*\(",
        r"\.setFocusPolicy\(\s*\d+",
        r"\.setFocusPolicy\(\s*Qt\.(NoFocus|TabFocus|ClickFocus|StrongFocus|WheelFocus)\s*\)",
        r"\.setFocus\(\s*True\s*\)",
        r"\.setFocus\(\s*False\s*\)",
        r"\.setCompletionMode\(\s*\d+",
        r"\.setCompletionMode\(\s*QCompleter\.\w+\s*\)",
        # QSizePolicy Qt5-style
        r"\bQSizePolicy\.(Expanding|MinimumExpanding|Preferred|Fixed|Minimum|Maximum|Ignored)\b",
        r"\bQSpacerItem\([^)]*QSizePolicy\.(Expanding|MinimumExpanding|Preferred|Fixed|Minimum|Maximum|Ignored)\b",

    ]
    rx = re.compile("|".join(patterns))
    results = []


    for f in _iter_py_files(paths):
        try:
            lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        except Exception:
            continue

        for i, line in enumerate(lines, 1):
            if line.lstrip().startswith("#"):
                continue
            if rx.search(line):
                results.append((str(f), i, line.strip()))

    return results

def findPatternHazards(paths, hazards=_HAZARDS):
    """
    Recherche des patterns simples définis dans le dict _HAZARDS.
    Chaque pattern est une regex associée à un message.
    """
    results = []

    for f in _iter_py_files(paths):
        try:
            lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        except Exception:
            continue

        for i, line in enumerate(lines, 1):
            if line.lstrip().startswith("#"):
                continue

            for rx, message in hazards.items():
                if re.search(rx, line):
                    results.append(
                        (str(f), i, rx, message, line.strip())
                    )

    return results

# ---------------------------------------------------------------------------
# Analyse des imports
# ---------------------------------------------------------------------------

def extractImportsWithLocations(paths, from_module="efiAnyQt"):
    """
    Extrait les imports:
        from <from_module>[.*] import A, B
    """
    locs = {}
    rx = re.compile(
        rf"^\s*from\s+{re.escape(from_module)}(?:\.[A-Za-z0-9_\.]+)?\s+import\s+(.+?)\s*$"
    )

    for f in _iter_py_files(paths):
        try:
            lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        except Exception:
            continue

        for i, line in enumerate(lines, 1):
            if line.lstrip().startswith("#"):
                continue
            m = rx.match(line)
            if not m:
                continue

            for name in m.group(1).split(","):
                name = name.strip()
                if not name or name == "...":
                    continue
                if " as " in name:
                    name = name.split(" as ", 1)[0].strip()
                locs.setdefault(name, []).append((str(f), i))

    return locs


def verifyReexportsFromSources(paths, from_module="efiAnyQt", ignore=None):
    """Vérifie que les symboles importés sont exportés par efiAnyQt."""
    ignore = set(ignore or [])
    locs = extractImportsWithLocations(paths, from_module)
    needed = sorted(set(locs) - ignore)

    mod = __import__(__name__)

    missing = [n for n in needed if not hasattr(mod, n)]
    present = [n for n in needed if hasattr(mod, n)]
    return missing, present, needed, {n: locs[n] for n in missing}


def printVerifyReport(paths, from_module="efiAnyQt", ignore=None):
    missing, present, needed, locations = verifyReexportsFromSources(
        paths, from_module, ignore
    )

    print(f"Symboles demandés      : {len(needed)}")
    print(f"Présents               : {len(present)}")
    print(f"Manquants              : {len(missing)}")

    if not missing:
        print("\nOK : tout est ré‑exporté.")
        return 0

    print("\n--- Manquants ---")
    for sym in missing:
        print(sym)
        for f, line in locations.get(sym, []):
            print(f"  - {f}:{line}")
    return 1


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="efiAnyQtScan",
        description=(
            "Analyse statique de code Python utilisant Qt (Qt5 / Qt6).\n\n"
            "Cet outil parcourt les fichiers Python afin de détecter des usages\n"
            "connus comme problématiques lors d’une migration vers Qt6 :\n"
            "- enums Qt5 obsolètes ou déplacés\n"
            "- enums Qt6 utilisés comme des entiers\n"
            "- méthodes supprimées (ex : QFontMetrics.width)\n"
            "- QSizePolicy et FocusPolicy Qt5-style\n\n"
            "Le code analysé n’est jamais exécuté."
        ),
        formatter_class=argparse.RawTextHelpFormatter,
    )

    sub = parser.add_subparsers(
        dest="cmd",
        required=True,
        title="Commandes disponibles",
        metavar="COMMAND",
    )

    p_haz = sub.add_parser(
        "hazards",
        help="Analyse statique et détection des usages Qt à risque",
        description=(
            "Analyse l’ensemble des fichiers Python fournis et détecte les\n"
            "usages Qt connus comme à risque (Qt5/Qt6).\n\n"
            "Inclut notamment :\n"
            "- enums Qt obsolètes\n"
            "- appels avec entiers au lieu d’enums typés\n"
            "- méthodes supprimées ou renommées\n"
            "- QSizePolicy et FocusPolicy non typés"
        ),
        )

    p_haz.add_argument(
        "paths",
        nargs="+",
        help=(
            "Fichiers ou répertoires à analyser.\n"
            "Les répertoires sont parcourus récursivement.\n"
            "Seuls les fichiers .py sont inspectés."
        ),
    )

    p_ver = sub.add_parser(
        "verify",
        help="Vérifie la cohérence des imports depuis un module",
        description=(
            "Analyse les imports de type :\n"
            "  from <module> import <symbol>\n\n"
            "et vérifie que les symboles sont bien ré‑exportés."
        ),
    )

    args = parser.parse_args(argv)
    if args.cmd == "hazards":
        hits = []
        # Hazards Qt6 int/enum : afficher la ligne de code
        for f, n, code in findQt6IntEnumHazards(args.paths):
            hits.append(
                (f, n, code, None, "Usage Qt6 à risque (enum/int, API typée)")
        )
        for f, n, pattern, msg, code in findPatternHazards(args.paths):
            hits.append(
                (f, n, code, pattern, msg)
        )
        if not hits:
            print("Aucun appel à risque détecté.")
            return 0
    

        for f, n, code, pattern, msg in hits:
            print(f"{f}:{n}")
            if  code:
                print(f"  Code    : {code}")
            if  pattern:
                print(f"  Pattern : {pattern}")
            print(f"  Message : {msg}\n")

        print(f"Total: {len(hits)} occurrence(s).")
        return 1
    
    
    if args.cmd == "verify":
        return printVerifyReport(
            args.paths, from_module=args.from_module, ignore=set(args.ignore)
        )
    return 2


if __name__ == "__main__":
    raise SystemExit(_main())
