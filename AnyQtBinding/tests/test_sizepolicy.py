from efiAnyQt import QSizePolicy

def test_sizepolicy_aliases():
    # Qt5-style aliases must exist
    assert hasattr(QSizePolicy, "Expanding")
    assert hasattr(QSizePolicy, "Fixed")

    # Qt6-style enum group must exist
    assert hasattr(QSizePolicy, "Policy")

    # Dual syntax must refer to the same values
    assert QSizePolicy.Expanding == QSizePolicy.Policy.Expanding
    assert QSizePolicy.Fixed == QSizePolicy.Policy.Fixed
