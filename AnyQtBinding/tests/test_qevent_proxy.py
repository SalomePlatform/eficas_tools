from efiAnyQt import QEvent

def test_qevent_proxy():
    assert hasattr(QEvent, "KeyPress")
    assert hasattr(QEvent, "FocusIn")
    # Qt6-style access must work
    assert hasattr(QEvent, "Type")
    assert hasattr(QEvent.Type, "KeyPress")
    assert hasattr(QEvent.Type, "FocusIn")

    # Both styles must refer to the same enum values
    assert QEvent.KeyPress == QEvent.Type.KeyPress
    assert QEvent.FocusIn == QEvent.Type.FocusIn

