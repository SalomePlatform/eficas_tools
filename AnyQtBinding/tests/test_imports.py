def test_import_efiAnyQt():
    import efiAnyQt
    assert efiAnyQt is not None
    assert hasattr(efiAnyQt, "Qt")
    assert hasattr(efiAnyQt, "QEvent")

