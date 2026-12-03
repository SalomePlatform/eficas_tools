from efiAnyQt import Qt


def test_qt_enum_qt5_qt6_compat():
    """
    Vérifie que chaque enum important est accessible :
    - en écriture Qt5 : Qt.X
    - en écriture Qt6 : Qt.Group.X
    - et que les deux désignent la même valeur
    """

    # (Qt5-name, Qt6-group, member)
    enums = [
        # Alignment / Orientation
        ("AlignLeft", "AlignmentFlag", "AlignLeft"),
        ("AlignRight", "AlignmentFlag", "AlignRight"),
        ("Horizontal", "Orientation", "Horizontal"),
        ("Vertical", "Orientation", "Vertical"),

        # CheckState
        ("Checked", "CheckState", "Checked"),
        ("Unchecked", "CheckState", "Unchecked"),

        # TimerType
        ("PreciseTimer", "TimerType", "PreciseTimer"),
        ("CoarseTimer", "TimerType", "CoarseTimer"),

        # FocusReason
        ("MouseFocusReason", "FocusReason", "MouseFocusReason"),
        ("TabFocusReason", "FocusReason", "TabFocusReason"),

        # GlobalColor
        ("black", "GlobalColor", "black"),
        ("red", "GlobalColor", "red"),
        ("transparent", "GlobalColor", "transparent"),

        # Item flags / roles
        ("ItemIsSelectable", "ItemFlag", "ItemIsSelectable"),
        ("DisplayRole", "ItemDataRole", "DisplayRole"),
    ]

    for qt5_name, group_name, member_name in enums:
        # Qt5-style
        assert hasattr(Qt, qt5_name), f"Qt.{qt5_name} absent"
        qt5_value = getattr(Qt, qt5_name)

        # Qt6-style
        assert hasattr(Qt, group_name), f"Qt.{group_name} absent"
        group = getattr(Qt, group_name)
        assert hasattr(group, member_name), f"{group_name}.{member_name} absent"
        qt6_value = getattr(group, member_name)

        # Équivalence
        assert qt5_value == qt6_value, (
            f"Incohérence : Qt.{qt5_name} != Qt.{group_name}.{member_name}"
        )
