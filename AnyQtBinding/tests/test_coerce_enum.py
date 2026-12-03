from efiAnyQt import coerceEnum, Qt

def _assert_coerce_dual(enum_group, qt5_value, qt6_value):
    v1 = coerceEnum(Qt, enum_group, qt5_value)
    v2 = coerceEnum(Qt, enum_group, qt6_value)
    assert v1 == v2

def test_coerce_enum_orientation():
    _assert_coerce_dual( "Orientation", Qt.Horizontal, Qt.Orientation.Horizontal,)

def test_coerce_enum_mouse_button():
    _assert_coerce_dual( "MouseButton", Qt.LeftButton, Qt.MouseButton.LeftButton,)

def test_coerce_enum_keyboard_modifier():
    _assert_coerce_dual( "KeyboardModifier", Qt.ControlModifier, Qt.KeyboardModifier.ControlModifier,)
