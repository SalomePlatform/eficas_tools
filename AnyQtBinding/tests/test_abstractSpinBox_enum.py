from efiAnyQt import QAbstractSpinBox

def test_abstractspinbox_buttonsymbols_enum():
    # Le groupe enum doit exister
    assert hasattr(QAbstractSpinBox, "ButtonSymbols")

    symbols = QAbstractSpinBox.ButtonSymbols

    # Valeurs normatives Qt (Qt5 + Qt6)
    required = (
        "UpDownArrows",
        "PlusMinus",
        "NoButtons",
    )

    for name in required:
        assert hasattr(symbols, name), f"Missing ButtonSymbols.{name}"


def test_abstractspinbox_qt5_style_aliases():
    # Aliases Qt5-style garantis par efiAnyQt
    assert hasattr(QAbstractSpinBox, "UpDownArrows")
    assert hasattr(QAbstractSpinBox, "PlusMinus")
    assert hasattr(QAbstractSpinBox, "NoButtons")

