from efiAnyQt import Qt

def test_qt_enum_values():
    assert hasattr(Qt, "AlignLeft")
    assert hasattr(Qt, "Horizontal")

    # Qt6-style enum groups must exist
    assert hasattr(Qt, "AlignmentFlag")
    assert hasattr(Qt, "Orientation")

    # Both styles must refer to the same values
    assert Qt.AlignLeft == Qt.AlignmentFlag.AlignLeft
    assert Qt.Horizontal == Qt.Orientation.Horizontal
