import AnyQtBinding as qtmod

def test_all_import():
    # Doit simplement fonctionner sans erreur
    assert True


def test_core_symbols_exposed():
    # Qt and QEvent must be exposed by the module
    assert hasattr(qtmod, "Qt")
    assert hasattr(qtmod, "QEvent")

    assert qtmod.Qt is not None
    assert qtmod.QEvent is not None




