
from efiAnyQt import Qt

def test_keyboard_modifier_identity():
    m1 = Qt.ControlModifier
    m2 = Qt.KeyboardModifier.ControlModifier
    assert m1 == m2

def test_mouse_button_identity():
    b1 = Qt.LeftButton
    b2 = Qt.MouseButton.LeftButton
    assert b1 == b2

def test_focus_policy_identity():
    f1 = Qt.StrongFocus
    f2 = Qt.FocusPolicy.StrongFocus
    assert f1 == f2
