from efiAnyQt import QListView, QAbstractItemView, QApplication, setSelectionMode
import sys

def test_multiple_helper_calls():
    app = QApplication.instance() or QApplication(sys.argv)
    view = QListView()
    # Qt5-style enums
    setSelectionMode(view, QAbstractItemView.SingleSelection)
    setSelectionMode(view, QAbstractItemView.MultiSelection)
    # Qt6-style enums
    setSelectionMode(
        view,
        QAbstractItemView.SelectionMode.SingleSelection,
    )
    setSelectionMode(
        view,
        QAbstractItemView.SelectionMode.MultiSelection,
    )

