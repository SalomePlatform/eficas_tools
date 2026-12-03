from efiAnyQt import ( QApplication, QListView, QAbstractItemView, setSelectionMode, setSelectionBehavior, setEditTriggers,)
import sys


def _selection_mode_single():
    if hasattr(QAbstractItemView, "SingleSelection"):
        return QAbstractItemView.SingleSelection            # Qt5
    return QAbstractItemView.SelectionMode.SingleSelection  # Qt6


def _selection_behavior_rows():
    if hasattr(QAbstractItemView, "SelectRows"):
        return QAbstractItemView.SelectRows                 # Qt5
    return QAbstractItemView.SelectionBehavior.SelectRows   # Qt6


def _edit_trigger_double_clicked():
    if hasattr(QAbstractItemView, "DoubleClicked"):
        return QAbstractItemView.DoubleClicked              # Qt5
    return QAbstractItemView.EditTrigger.DoubleClicked      # Qt6


def test_selection_mode_helper():
    app = QApplication.instance() or QApplication(sys.argv)
    view = QListView()
    setSelectionMode(view, _selection_mode_single())


def test_selection_behavior_helper():
    app = QApplication.instance() or QApplication(sys.argv)
    view = QListView()
    setSelectionBehavior(view, _selection_behavior_rows())


def test_edit_triggers_helper():
    app = QApplication.instance() or QApplication(sys.argv)
    view = QListView()
    setEditTriggers(view, _edit_trigger_double_clicked())
