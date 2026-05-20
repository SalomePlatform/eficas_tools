from efiAnyQt import QApplication, textWidth, QFontMetrics
import sys

def test_text_width():
    app = QApplication.instance() or QApplication(sys.argv)
    metrics = QFontMetrics(app.font())
    w = textWidth(metrics, "abc")
    assert isinstance(w, int)
    assert w > 0

    # Cas limite : chaîne vide (doit rester valide Qt5 / Qt6)
    w_empty = textWidth(metrics, "")
    assert isinstance(w_empty, int)
    assert w_empty >= 0
