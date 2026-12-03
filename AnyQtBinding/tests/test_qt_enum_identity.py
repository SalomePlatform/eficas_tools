from efiAnyQt import Qt

def test_qt_enum_identity():
    """
    Test canonique du contrat Qt.

    - Qt accepte l'écriture Qt5-style
    - Qt accepte l'écriture Qt6-style
    - Les deux sont strictement équivalentes
    """

    # Qt5-style
    a1 = Qt.AlignLeft
    assert a1 == Qt.AlignLeft

    # Qt6-style
    a2 = Qt.AlignmentFlag.AlignLeft
    assert a2 == Qt.AlignmentFlag.AlignLeft

    # Équivalence stricte
    assert a1 == a2
    assert int(a1) == int(a2)
