# test_efiAnyQtScan_asserts.py
"""
Tests fonctionnels avec assertions pour efiAnyQtScan.py

- vérifie que les patterns à risque sont détectés
- vérifie que les patterns valides ne sont PAS détectés
"""

import subprocess
import sys
from pathlib import Path


def run_scan():
    """Lance efiAnyQtScan.py sur le fichier de test et capture le résultat."""
    here = Path(__file__).resolve().parent
    root = here.parent

    scanner = root / "efiAnyQtScan.py"
    test_file = here / "file_for_test_efiAnyQtScan.py"

    assert scanner.exists(), "efiAnyQtScan.py introuvable"
    assert test_file.exists(), "Fichier de test efiAnyQtScan introuvable"

    cmd = [
        sys.executable,
        str(scanner),
        "hazards",
        str(test_file),
    ]

    proc = subprocess.run(
        cmd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

 
    return proc.returncode, proc.stdout


def test_efiAnyQtScan_file():
    returncode, output = run_scan()

    # ------------------------------------------------------------------
    # ASSERTS POSITIFS : DOIVENT ÊTRE DÉTECTÉS
    # ------------------------------------------------------------------

    must_be_detected = [
        "QAbstractItemView.SelectRows",
        "QAbstractItemView.DoubleClicked",
        "QMessageBox.AcceptRole",
        "QMessageBox.RejectRole",
        "Qt.SingleSelection",
        "view.SingleSelection",
        "int(Qt.AlignLeft)",
        "view.setSelectionMode(3)",
        "view.setEditTriggers(2)",
        "view.setFocusPolicy(1)",
        "QSizePolicy.Expanding",
        "fm.width",
        "Usage Qt6 à risque (enum/int, API typée)",
    ]

    for pattern in must_be_detected:
        assert pattern in output, f"❌ NON détecté mais attendu : {pattern}"

    # ------------------------------------------------------------------
    # ASSERTS NÉGATIFS : NE DOIVENT PAS ÊTRE DÉTECTÉS
    # ------------------------------------------------------------------

    must_not_be_detected = [
        "SelectionMode.SingleSelection",
        "QAbstractItemView.SelectionMode.SingleSelection",
        "value = int(3)",
        "Qt.AlignmentFlag.AlignL",
    ]

    for pattern in must_not_be_detected:
        assert pattern not in output, f"❌ FAUSSE ALERTE détectée : {pattern}"

    # ------------------------------------------------------------------
    # CODE DE RETOUR
    # ------------------------------------------------------------------

    assert returncode == 1, (
        f"❌ Code de retour incorrect : {returncode} (attendu: 1)"
    )

#    print("\n✅ Tous les tests efiAnyQtScan sont PASSÉS ✅")


# if __name__ == "__main__":
 #   main()
