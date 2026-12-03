# Fichier de test pour efiAnyQtScan
# Objectif : déclencher les patterns essentiels Qt5 -> Qt6

# ----------------------------------------------------------------------
# Enums Qt5 invalides ou déplacés
# ----------------------------------------------------------------------

QAbstractItemView.SelectRows
QAbstractItemView.DoubleClicked
QMessageBox.AcceptRole
QMessageBox.RejectRole
Qt.SingleSelection

# ----------------------------------------------------------------------
# Accès enum via une instance (interdit en Qt6)
# ----------------------------------------------------------------------

view.SingleSelection
table.SelectRows
self.DoubleClicked

# Accès valides (doivent rester silencieux)
SelectionMode.SingleSelection
QAbstractItemView.SelectionMode.SingleSelection

# ----------------------------------------------------------------------
# Usage explicite de int(enum)
# ----------------------------------------------------------------------

x = int(Qt.AlignLeft)
y = int(QAbstractItemView.SingleSelection)
z = int(MyEnum.Value)

# Cas non problématique
value = int(3)

# ----------------------------------------------------------------------
# Int passés aux APIs Qt6 typées
# ----------------------------------------------------------------------

view.setSelectionMode(3)
view.setEditTriggers(2)
view.setFocusPolicy(1)
view.setContextMenuPolicy(0)

layout = QBoxLayout(2, parent)

# ----------------------------------------------------------------------
# Enums Qt5-style encore présents
# ----------------------------------------------------------------------

QSizePolicy.Expanding
QSizePolicy.Preferred

# ----------------------------------------------------------------------
# API Qt modifiée / supprimée en Qt6
# ----------------------------------------------------------------------

fm = QFontMetrics(font)
w = fm.width("abc")
view.fontMetrics().width("abc")

# ----------------------------------------------------------------------
# Appels Qt6 corrects (doivent rester silencieux)
# ----------------------------------------------------------------------

view.setSelectionMode(
    QAbstractItemView.SelectionMode.SingleSelection
)

flags = Qt.AlignmentFlag.AlignL

# test_qt_code.py

from PyQt6.QtWidgets import QListView, QSizePolicy
from PyQt6.QtGui import QFontMetrics
from PyQt6.QtCore import Qt

view = QListView()

# Enum Qt utilisé comme entier
view.setSelectionMode(2)

# Qt5-style enum
view.setSelectionMode(Qt.SingleSelection)

# FocusPolicy incorrect
view.setFocusPolicy(1)
view.setFocusPolicy(Qt.TabFocus)

# QFontMetrics.width supprimé en Qt6
fm = QFontMetrics(view.font())
w = fm.width("Hello")

# QSizePolicy Qt5-style
policy = QSizePolicy.Expanding


