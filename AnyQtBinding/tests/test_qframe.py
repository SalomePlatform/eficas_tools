from efiAnyQt import QFrame

def test_qframe_aliases():
    assert hasattr(QFrame, "NoFrame")
    assert hasattr(QFrame, "Box")
    assert hasattr(QFrame, "Sunken")
    # Qt6-style enum groups must exist
    assert hasattr(QFrame, "Shape")
    assert hasattr(QFrame, "Shadow")

    # Dual syntax must refer to the same values
    assert QFrame.NoFrame == QFrame.Shape.NoFrame
    assert QFrame.Box == QFrame.Shape.Box
    assert QFrame.Sunken == QFrame.Shadow.Sunken
