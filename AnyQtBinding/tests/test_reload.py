import importlib
import efiAnyQt

def test_reload_module():
    module = importlib.reload(efiAnyQt)
    assert module is not None
    assert hasattr(module, "Qt")
    assert hasattr(module, "QEvent")
    assert hasattr(module, "QApplication")
