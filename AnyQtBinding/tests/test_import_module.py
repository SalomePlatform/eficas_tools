import efiAnyQt

def test_core_symbols_exposed():
    assert hasattr(efiAnyQt, "Qt")
    assert hasattr(efiAnyQt, "QEvent")

    assert efiAnyQt.Qt is not None
    assert efiAnyQt.QEvent is not None
