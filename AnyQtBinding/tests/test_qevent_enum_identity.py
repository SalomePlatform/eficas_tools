from efiAnyQt import QEvent

def test_qevent_enum_identity():
    """
    Test canonique du contrat QEvent.

    - QEvent doit accepter l'écriture Qt5-style (QEvent.KeyPress)
    - QEvent doit accepter l'écriture Qt6-style (QEvent.Type.KeyPress)
    - Les deux doivent être strictement équivalentes
    """

    # Qt5-style enum
    e1 = QEvent.KeyPress
    assert e1 == QEvent.KeyPress

    # Qt6-style enum
    e2 = QEvent.Type.KeyPress
    assert e2 == QEvent.Type.KeyPress

    # Les deux écritures doivent être strictement équivalentes
    assert e1 == e2
    assert int(e1) == int(e2)
