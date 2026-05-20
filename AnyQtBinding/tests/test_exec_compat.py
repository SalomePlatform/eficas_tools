from efiAnyQt import QApplication
import sys

def test_exec_and_exec_compat():
    app = QApplication.instance() or QApplication(sys.argv)
    # Les deux noms doivent exister
    assert hasattr(app, "exec")
    assert hasattr(app, "exec_")
    # Et être appelables (Qt5 / Qt6)
    assert callable(app.exec)
    assert callable(app.exec_)
