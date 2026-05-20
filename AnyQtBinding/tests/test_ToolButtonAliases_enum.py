from efiAnyQt import QToolButton

def test_toolbutton_popupmode_enum():
    # Le groupe enum doit exister
    assert hasattr(QToolButton, "ToolButtonPopupMode")

    modes = QToolButton.ToolButtonPopupMode

    # Valeurs normatives Qt
    required = (
        "DelayedPopup",
        "MenuButtonPopup",
        "InstantPopup",
    )

    for name in required:
        assert hasattr(modes, name), f"Missing ToolButtonPopupMode.{name}"
