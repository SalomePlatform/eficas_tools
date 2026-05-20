from efiAnyQt import QMessageBox

def test_messagebox_buttonrole_enum():
    # Enum group exists
    assert hasattr(QMessageBox, "ButtonRole")

    roles = QMessageBox.ButtonRole

    # Core roles (Qt guaranteed)
    required = (
        "AcceptRole",
        "RejectRole",
        "YesRole",
        "NoRole",
        "ApplyRole",
        "ResetRole",
        "HelpRole",
        "ActionRole",
        "DestructiveRole",
        "InvalidRole",
    )

    for name in required:
        assert hasattr(roles, name), f"Missing QMessageBox.ButtonRole.{name}"


def test_buttonrole_enum_has_numeric_value():
    role = QMessageBox.ButtonRole.AcceptRole
    if hasattr(role, "value"):
        assert isinstance(role.value, int)
    else:
        assert isinstance(int(role), int)

