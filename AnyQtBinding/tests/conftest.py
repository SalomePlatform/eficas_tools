import sys
import os
from pathlib import Path
import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"

pathAny = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(pathAny))
print (pathAny)
from efiAnyQt import QApplication

@pytest.fixture(scope="session", autouse=True)
def ensure_qt_app():
    from efiAnyQt import QApplication
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    yield
