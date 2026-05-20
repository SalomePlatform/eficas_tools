from efiAnyQt import ( QWidget, QDialog, QMessageBox,
    QFileDialog, QMenu, QSizePolicy, QFrame, QPalette,)

def test_reexports_exist():
    # QtWidgets / QtGui classes must be re-exported by efiAnyQt
    assert QWidget is not None
    assert QDialog is not None
    assert QMessageBox is not None
    assert QFileDialog is not None
    assert QMenu is not None

    assert QSizePolicy is not None
    assert QFrame is not None
    assert QPalette is not None
