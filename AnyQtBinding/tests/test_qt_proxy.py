from efiAnyQt import Qt

def test_qt_proxy_basic_enums():
    assert hasattr(Qt, "AlignLeft")
    assert hasattr(Qt, "Horizontal")
    assert hasattr(Qt, "Vertical")

    # Qt6-style enum groups must exist
    assert hasattr(Qt, "AlignmentFlag")
    assert hasattr(Qt, "Orientation")

    # Dual syntax must refer to the same values
    assert Qt.AlignLeft == Qt.AlignmentFlag.AlignLeft
    assert Qt.Horizontal == Qt.Orientation.Horizontal
    assert Qt.Vertical == Qt.Orientation.Vertical
