from efiAnyQt import Qt, QEvent, QApplication, QWidget

def test_public_objects_exist():
    assert Qt is not None
    assert QEvent is not None
    assert QApplication is not None
    assert QWidget is not None
def test_public_objects_are_usable():
    # Qt enums: Qt5-style and Qt6-style must both work
    assert Qt.AlignLeft == Qt.AlignmentFlag.AlignLeft

    # QEvent enums: Qt5-style and Qt6-style must both work
    assert (
        QEvent.MouseButtonPress
        == QEvent.Type.MouseButtonPress
    )
