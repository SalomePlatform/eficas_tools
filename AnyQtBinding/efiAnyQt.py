# -*- coding: utf-8 -*-
# Copyright (C) 2007 - 2026 EDF R&D
#
# This library is free software; you can redistribute it and/or
# modify it under the terms of the GNU Lesser General Public
# License as published by the Free Software Foundation; either
# version 2.1 of the License.
#
# This library is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public
# License along with this library; if not, write to the Free Software
# Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307 USA
#
# See http://www.salome-platform.org/ or email : webmaster.salome@opencascade.com
#

"""
efiAnyQt

Abstraction Qt réutilisable (PySide2 / PySide6 / PyQt5 / PyQt6).

Objectifs :
- Imports uniques : from efiAnyQt import QWidget, Qt, QEvent, ...
- Compatibilité Qt5/Qt6 sur les enums (Qt.Key_Down, QEvent.KeyPress, Qt.AlignLeft, ...)
- Compatibilité exec_ / exec (Qt5/Qt6) sans modifier les call-sites
- Ré-exports limités aux symboles réellement utilisés dans EFICAS (widgets + core)
- Sélection automatique du binding Qt
- Enums Qt5-style compatibles Qt6 (Qt.black, Qt.WA_DeleteOnClose, QEvent.FocusIn, ...)
- Helpers pour Qt6 strict (coercition int -> enum)
- Compat exec_ / exec
Variable d'environnement :
- EFICAS_QT_API : ordre de préférence (ex: "PySide6,PyQt6,PySide2,PyQt5")
"""


from __future__ import annotations
import sys
import os

# -------------------------------------------------
# 1) Sélection du binding Qt
# -------------------------------------------------

#_preference = os.environ.get( "EFICAS_QT_API", "PySide6,PyQt6,PySide2,PyQt5",).lower().split(",")

_preference = os.environ.get( "EFICAS_QT_API", "PySide6,PyQt6,PySide2,PyQt5",)
_preference = [ api.strip().lower() for api in _preference.split(",") ]


debug = 1

def _tryImport(api: str):
    try:
        if api == "pyside6":
            import PySide6  
            if debug : print ("PySide6")
            return "PySide6"
        if api == "pyqt6":
            import PyQt6 
            if debug : print ("PyQt6")
            return "PyQt6"
        if api == "pyside2":
            import PySide2 
            if debug : print ("PySide2")
            return "PySide2"
        if api == "pyqt5":
            import PyQt5  
            if debug : print ("PyQt5")
            return "PyQt5"
    except ImportError:
        return None


def _selectQtApi() -> str:
    for api in _preference:
        api = api.strip().lower()
        binding = _tryImport(api.strip())
        if binding:
            return binding
    raise ImportError("Aucun binding Qt trouvé (PySide6, PyQt6, PySide2, PyQt5)")


qtApi = _selectQtApi()


ENUM_GROUPS = (
    # Core
    "Type", "TimerType", "FocusReason", "GlobalColor",
    "CheckState", "ItemFlag", "ItemDataRole",
    "DropAction", "DropActions",   
    "CursorShape", "Key",
    "ApplicationAttribute",
    "HighDpiScaleFactorRoundingPolicy",
    # Input
    "KeyboardModifier", "KeyboardModifiers",
    "MouseButton", "MouseButtons",
    "GestureType", "GestureState",
    "InputMethodHint",
    # Text / Layout
    "AlignmentFlag", "TextElideMode", "TextFormat",
    "TextInteractionFlag", "LayoutDirection",
    "ToolButtonStyle",
    "SizeHintPolicy",
    # Views / Models
    "SelectionMode", "SelectionBehavior", "EditTrigger",
    "DragDropMode", "SortOrder", "ItemSelectionMode",
    # Headers / Views
    "ResizeMode", "SectionResizeMode",
    # Window / UI
    "ContextMenuPolicy", "DockWidgetArea", "ToolBarArea", "WindowType",
    "WindowFlags", "WindowState", "WindowModality", "FocusPolicy",
    # Scroll / direction
    "Orientation", "ScrollBarPolicy", "ArrowType", "Corner",
    # Painter / Style
    "PenStyle", "BrushStyle", "FillRule", "CompositionMode",
    "RenderHint", "TransformationMode", "AspectRatioMode",
    # Events / shortcuts
    "EventPriority", "ShortcutContext",
    # IO / matching
    "MatchFlag", "MatchFlags", "CaseSensitivity",
    # Widgets misc
    "CompletionMode", "InsertPolicy", "MenuRole", "ButtonRole",
)



# -------------------------------------------------
# 2) Imports Qt unifiés
# -------------------------------------------------

if qtApi == "PySide6":
    from PySide6 import QtCore as qtCore
    from PySide6 import QtGui as qtGui
    from PySide6 import QtWidgets as qtWidgets
    signal = qtCore.Signal
    slot = qtCore.Slot
    property = qtCore.Property
elif qtApi == "PyQt6":
    from PyQt6 import QtCore as qtCore
    from PyQt6 import QtGui as qtGui
    from PyQt6 import QtWidgets as qtWidgets
    signal = qtCore.pyqtSignal
    slot = qtCore.pyqtSlot
    property = qtCore.pyqtProperty
elif qtApi == "PySide2":
    from PySide2 import QtCore as qtCore
    from PySide2 import QtGui as qtGui
    from PySide2 import QtWidgets as qtWidgets
    signal = qtCore.Signal
    slot = qtCore.Slot
    property = qtCore.Property
elif qtApi == "PyQt5":
    from PyQt5 import QtCore as qtCore
    from PyQt5 import QtGui as qtGui
    from PyQt5 import QtWidgets as qtWidgets
    signal = qtCore.pyqtSignal
    slot = qtCore.pyqtSlot
    property = qtCore.pyqtProperty


Signal = signal
Slot = slot
Property = property


# -------------------------------------------------
# 3) Proxy ENUM GÉNÉRIQUE
# -------------------------------------------------

class _EnumProxy:
    """
    Proxy générique pour permettre :
      - Qt.Enum
      - Qt.Group.Enum
      - QEvent.Enum
      - QEvent.Type.Enum
    Implémente un cache interne pour accélérer
    les accès répétés aux enums.
    """

    __slots__ = ("_owner", "_cache")
    _MISSING = object()  # sentinelle interne

    def __init__(self, owner):
        self._owner = owner
        self._cache = {}

    def __getattr__(self, name):
        # 1) Cache
        cached = self._cache.get(name, _EnumProxy._MISSING)
        if cached is not _EnumProxy._MISSING:
            return cached

        # 2) Recherche dans les groupes d'enum (Qt6)
        for group_name in ENUM_GROUPS:
            group = getattr(self._owner, group_name, None)
            if group and hasattr(group, name):
                value = getattr(group, name)
                self._cache[name] = value
                return value

        # 3) Accès direct (Qt5 style)
        if hasattr(self._owner, name):
            value = getattr(self._owner, name)
            self._cache[name] = value
            return value

        # 4) Absence : mise en cache négative
        self._cache[name] = _EnumProxy._MISSING
        raise AttributeError(f"{self._owner.__name__} has no attribute {name}")

# Proxies principaux
Qt = _EnumProxy(qtCore.Qt)
QEvent = _EnumProxy(qtCore.QEvent)

# -------------------------------------------------
# 4) Ré-exports 
# -------------------------------------------------

# QtWidgets
QAbstractItemView = qtWidgets.QAbstractItemView
QAbstractSlider = qtWidgets.QAbstractSlider
QAbstractSpinBox = qtWidgets.QAbstractSpinBox
QApplication = qtWidgets.QApplication
QBoxLayout = qtWidgets.QBoxLayout
QButtonGroup = qtWidgets.QButtonGroup
QCheckBox = qtWidgets.QCheckBox
QColorDialog = qtWidgets.QColorDialog
QComboBox = qtWidgets.QComboBox
QCompleter = qtWidgets.QCompleter
QDialog = qtWidgets.QDialog
QDialogButtonBox = qtWidgets.QDialogButtonBox
QDockWidget = qtWidgets.QDockWidget
QDoubleSpinBox = qtWidgets.QDoubleSpinBox
QFileDialog = qtWidgets.QFileDialog
QFormLayout = qtWidgets.QFormLayout
QFrame = qtWidgets.QFrame
QFontDialog = qtWidgets.QFontDialog
QGridLayout = qtWidgets.QGridLayout
QGroupBox = qtWidgets.QGroupBox
QHBoxLayout = qtWidgets.QHBoxLayout
QHeaderView = qtWidgets.QHeaderView
QInputDialog = qtWidgets.QInputDialog
QLabel = qtWidgets.QLabel
QLineEdit = qtWidgets.QLineEdit
QListView = qtWidgets.QListView
QListWidgetItem = qtWidgets.QListWidgetItem
QMainWindow = qtWidgets.QMainWindow
QMenu = qtWidgets.QMenu
QMessageBox = qtWidgets.QMessageBox
QPlainTextEdit = qtWidgets.QPlainTextEdit
QProgressBar = qtWidgets.QProgressBar
QPushButton = qtWidgets.QPushButton
QRadioButton = qtWidgets.QRadioButton
QScrollArea = qtWidgets.QScrollArea
QScrollBar = qtWidgets.QScrollBar
QSizePolicy = qtWidgets.QSizePolicy
QSlider = qtWidgets.QSlider
QSpacerItem = qtWidgets.QSpacerItem
QSpinBox = qtWidgets.QSpinBox
QSplitter = qtWidgets.QSplitter
QStatusBar = qtWidgets.QStatusBar
QTabWidget = qtWidgets.QTabWidget
QTableView = qtWidgets.QTableView
QTableWidget = qtWidgets.QTableWidget
QTableWidgetItem = qtWidgets.QTableWidgetItem
QTextEdit = qtWidgets.QTextEdit
QToolButton = qtWidgets.QToolButton
QToolTip = qtWidgets.QToolTip
QTreeView = qtWidgets.QTreeView

QTreeWidget = qtWidgets.QTreeWidget
QTreeWidgetItem = qtWidgets.QTreeWidgetItem
QVBoxLayout = qtWidgets.QVBoxLayout
QWidget = qtWidgets.QWidget
QWizard = qtWidgets.QWizard




# QAction : Qt6 -> QtGui, Qt5 parfois QtWidgets
QAction = getattr(qtGui, "QAction", None) or getattr(qtWidgets, "QAction")

# QtGui
QBrush = qtGui.QBrush
QColor = qtGui.QColor
QFont = qtGui.QFont
QFontInfo = qtGui.QFontInfo
QFontMetrics = qtGui.QFontMetrics
QIcon = qtGui.QIcon
QPalette = qtGui.QPalette
QPainter = qtGui.QPainter
QPen = qtGui.QPen
QPixmap = qtGui.QPixmap


# QtCore
QDate = qtCore.QDate
QDateTime = qtCore.QDateTime
QDir = getattr(qtCore, "QDir", None)
QFileInfo = qtCore.QFileInfo
QObject = qtCore.QObject
QProcess = getattr(qtCore, "QProcess", None)
QProcessEnvironment = getattr(qtCore, "QProcessEnvironment", None)
QRect = qtCore.QRect
QSize = qtCore.QSize
QTimer = qtCore.QTimer
QVariant = getattr(qtCore, "QVariant", object)


#-----------------------------------------
# 5) Helpers
#-----------------------------------------

def _ensureSizePolicyAliases():
    """
    Qt6/PyQt6: QSizePolicy.Policy.Expanding
    Qt5:       QSizePolicy.Expanding
    -> Ajoute des alias Qt5-style si manquants.
    """
    sp = QSizePolicy
    policy_enum = getattr(sp, "Policy", None)
    if policy_enum is None:
        return

    names = (
        "Fixed", "Minimum", "Maximum", "Preferred",
        "Expanding", "MinimumExpanding", "Ignored",
    )
    for name in names:
        if not hasattr(sp, name) and hasattr(policy_enum, name):
            setattr(sp, name, getattr(policy_enum, name))
_ensureSizePolicyAliases()

def _ensureCompleterAliases():
    """
    Qt6 : QCompleter.CompletionMode.PopupCompletion
    Qt5 : souvent QCompleter.PopupCompletion
    -> Ajoute des alias Qt5-style si manquants.
    """
    comp = QCompleter
    enum = getattr(comp, "CompletionMode", None)
    if enum is None:
        return

    for name in ("PopupCompletion", "InlineCompletion", "UnfilteredPopupCompletion"):
        if not hasattr(comp, name) and hasattr(enum, name):
            setattr(comp, name, getattr(enum, name))

_ensureCompleterAliases()

def _ensureQFrameAliases():
    """
    Qt6/PyQt6/PySide6 : QFrame.Shape.NoFrame
    Qt5/PyQt5/PySide2 : QFrame.NoFrame
    -> Ajoute des alias Qt5-style si manquants.
    """
    fr = QFrame
    shape_enum = getattr(fr, "Shape", None)
    shadow_enum = getattr(fr, "Shadow", None)

    # Alias pour les formes
    if shape_enum is not None:
        for name in ("NoFrame", "Box", "Panel", "StyledPanel", "HLine", "VLine", "WinPanel"):
            if not hasattr(fr, name) and hasattr(shape_enum, name):
                setattr(fr, name, getattr(shape_enum, name))

    # Alias pour les ombres
    if shadow_enum is not None:
        for name in ("Plain", "Raised", "Sunken"):
            if not hasattr(fr, name) and hasattr(shadow_enum, name):
                setattr(fr, name, getattr(shadow_enum, name))

_ensureQFrameAliases()


def _ensureSliderActionAliases():
    """
    Qt6: QAbstractSlider.SliderAction.SliderToMaximum
    Qt5: parfois accessible en direct sur QAbstractSlider/QScrollBar
    -> Ajoute des alias Qt5-style sur QScrollBar (et QAbstractSlider) si manquants.
    """
    absld = QAbstractSlider
    action_enum = getattr(absld, "SliderAction", None)
    if action_enum is None:
        return

    names = (
        "SliderToMinimum", "SliderToMaximum",
        "SliderSingleStepAdd", "SliderSingleStepSub",
        "SliderPageStepAdd", "SliderPageStepSub",
        "SliderMove",
        "SliderNoAction",
    )

    # Alias sur QAbstractSlider
    for name in names:
        if not hasattr(absld, name) and hasattr(action_enum, name):
            setattr(absld, name, getattr(action_enum, name))

    # Alias sur QScrollBar (pour pour compat code existant)
    sb = QScrollBar
    for name in names:
        if not hasattr(sb, name) and hasattr(action_enum, name):
            setattr(sb, name, getattr(action_enum, name))

_ensureSliderActionAliases()

def _ensureQPaletteAliases():
    """
    Qt6/PyQt6/PySide6 : QPalette.ColorRole.WindowText (et autres roles)
    Qt5/PyQt5/PySide2 : QPalette.WindowText (et autres roles souvent à plat)
    -> Ajoute des alias Qt5-style si manquants.
    """
    pal = qtGui.QPalette
    role_enum = getattr(pal, "ColorRole", None)
    if role_enum is None:
        return

    # Rôles usuels (tu peux étendre si besoin)
    names = (
        "Window", "WindowText",
        "Base", "Text",
        "Button", "ButtonText",
        "ToolTipBase", "ToolTipText",
        "Highlight", "HighlightedText",
        "BrightText",
        "Link", "LinkVisited",
        "AlternateBase",
        "PlaceholderText",
    )

    for name in names:
        if not hasattr(pal, name) and hasattr(role_enum, name):
            setattr(pal, name, getattr(role_enum, name))


_ensureQPaletteAliases()

def _ensureQPaletteGroupAliases():
    """
    Qt6: QPalette.ColorGroup.Active / Disabled / Inactive
    Qt5: QPalette.Active / Disabled / Inactive
    -> Ajoute des alias Qt5-style si manquants.
    """
    pal = qtGui.QPalette
    group_enum = getattr(pal, "ColorGroup", None)
    if group_enum is None:
        return

    names = ("Active", "Disabled", "Inactive", "Normal")
    for name in names:
        if not hasattr(pal, name) and hasattr(group_enum, name):
            setattr(pal, name, getattr(group_enum, name))

_ensureQPaletteGroupAliases()

def _ensureViewEnumAliases():
    """
    Alias Qt5-style pour quelques enums de vues / header fréquemment utilisés.
    """
    # QAbstractItemView.SelectionMode : ExtendedSelection, SingleSelection...
    aiv = QAbstractItemView
    sel = getattr(aiv, "SelectionMode", None)
    if sel is not None:
        for name in ("NoSelection", "SingleSelection", "MultiSelection", "ExtendedSelection", "ContiguousSelection"):
            if not hasattr(aiv, name) and hasattr(sel, name):
                setattr(aiv, name, getattr(sel, name))

    # QHeaderView.ResizeMode : Stretch, ResizeToContents...
    hv = QHeaderView
    rm = getattr(hv, "ResizeMode", None)
    if rm is not None:
        for name in ("Interactive", "Fixed", "Stretch", "ResizeToContents"):
            if not hasattr(hv, name) and hasattr(rm, name):
                setattr(hv, name, getattr(rm, name))

    # QListView.ViewMode : ListMode, IconMode...
    lv = QListView
    vm = getattr(lv, "ViewMode", None)
    if vm is not None:
        for name in ("ListMode", "IconMode"):
            if not hasattr(lv, name) and hasattr(vm, name):
                setattr(lv, name, getattr(vm, name))

_ensureViewEnumAliases()

def _ensureQActionMenuRoleAliases():
    """
    Qt6 : QAction.MenuRole.AboutRole, QuitRole, etc.
    Qt5 : QAction.AboutRole, QuitRole, etc.
    -> Ajoute des alias Qt5-style si manquants.
    """
    act = QAction
    enum = getattr(act, "MenuRole", None)
    if enum is None:
        return

    names = (
        "NoRole",
        "TextHeuristicRole",
        "ApplicationSpecificRole",
        "AboutQtRole",
        "AboutRole",
        "PreferencesRole",
        "QuitRole",
    )

    for name in names:
        if not hasattr(act, name) and hasattr(enum, name):
            setattr(act, name, getattr(enum, name))

_ensureQActionMenuRoleAliases()
def _ensureDialogButtonBoxAliases():
    box = QDialogButtonBox
    enum = getattr(box, "StandardButton", None)
    if enum is None:
        return

    names = (
        "Ok", "Cancel", "Yes", "No",
        "Apply", "Close", "Save", "Open",
        "Reset", "RestoreDefaults", "Help",
    )

    for name in names:
        if not hasattr(box, name) and hasattr(enum, name):
            setattr(box, name, getattr(enum, name))

_ensureDialogButtonBoxAliases()

def _ensureSpinBoxAliases():
    sb = QAbstractSpinBox
    enum = getattr(sb, "ButtonSymbols", None)
    if enum is None:
        return

    for name in ("UpDownArrows", "NoButtons", "PlusMinus"):
        if not hasattr(sb, name) and hasattr(enum, name):
            setattr(sb, name, getattr(enum, name))

_ensureSpinBoxAliases()

def _ensureToolButtonAliases():
    tb = QToolButton
    enum = getattr(tb, "ToolButtonPopupMode", None)
    if enum is None:
        return

    for name in ("DelayedPopup", "MenuButtonPopup", "InstantPopup"):
        if not hasattr(tb, name) and hasattr(enum, name):
            setattr(tb, name, getattr(enum, name))

_ensureToolButtonAliases()


def _ensureExecUnderscore(cls):
    """Crée exec_ = exec quand exec_ n'existe pas (PyQt6/Qt6)."""
    try:
        if hasattr(cls, "exec") and not hasattr(cls, "exec_"):
            cls.exec_ = cls.exec
        elif hasattr(cls, "exec_") and not hasattr(cls, "exec"):
            cls.exec = cls.exec_
    except Exception:
        pass

def coerceFlags(enumOwner, enumGroupName: str, value):
    """
    Gère les flags combinés :
        Qt.AlignLeft | Qt.AlignTop
    """
    enumGroup = getattr(enumOwner, enumGroupName, None)
    if enumGroup is None:
        return value

    try:
        return enumGroup(value)
    except Exception:
        return value


def coerceEnum(enumOwner, enumGroupName: str, value):
    """Convertit un int legacy en enum Qt6 typé si nécessaire.

    - enumOwner : classe Qt (ex: QAbstractItemView)
    - enumGroupName : ex "SelectionMode", "Direction", "ResizeMode" ...
    - value : int (legacy) ou enum déjà typé

    Si l'enum group n'existe pas, retourne value (Qt5 tolérant).
    """
    if value is None or not isinstance(value, int):
        return value

    enumGroup = getattr(enumOwner, enumGroupName, None)
    if enumGroup is None:
        return value

    try:
        return enumGroup(value)
    except Exception:
        return value


# ---------------------------------
# 6) Helpers ciblés pour les enums 
# -----------------------------------


def setSelectionMode(view, mode: int):
    view.setSelectionMode(coerceEnum(QAbstractItemView, "SelectionMode", mode))


def setSelectionBehavior(view, behavior: int):
    view.setSelectionBehavior(coerceEnum(QAbstractItemView, "SelectionBehavior", behavior))


def setDragDropMode(view, mode: int):
    view.setDragDropMode(coerceEnum(QAbstractItemView, "DragDropMode", mode))


def setEditTriggers(view, triggers: int):
    view.setEditTriggers(coerceEnum(QAbstractItemView, "EditTrigger", triggers))


def setViewMode(listView, mode: int):
    # QListView.ViewMode
    listView.setViewMode(coerceEnum(QListView, "ViewMode", mode))


def setSectionResizeMode(header, mode: int, logicalIndex=None):
    # QHeaderView.ResizeMode
    coerced = coerceEnum(QHeaderView, "ResizeMode", mode)
    if logicalIndex is None:
        header.setSectionResizeMode(coerced)
    else:
        header.setSectionResizeMode(logicalIndex, coerced)


def setContextMenuPolicy(widget, policy: int):
    widget.setContextMenuPolicy(coerceEnum(Qt, "ContextMenuPolicy", policy))


def setOrientation(widget, orientation: int):
    if hasattr(widget, "setOrientation"):
        widget.setOrientation(coerceEnum(Qt, "Orientation", orientation))


def setSortOrder(widget, order: int):
    if hasattr(widget, "setSortOrder"):
        widget.setSortOrder(coerceEnum(Qt, "SortOrder", order))


def setTextElideMode(widget, mode: int):
    if hasattr(widget, "setTextElideMode"):
        widget.setTextElideMode(coerceEnum(Qt, "TextElideMode", mode))


def makeQBoxLayout(direction: int, parent=None):
    return QBoxLayout( coerceEnum(QBoxLayout, "Direction", direction),
        parent,
    )


def textWidth(fontMetrics, text):
    """Largeur d’un texte: Qt6 -> horizontalAdvance, Qt5 -> width (fallback)."""
    if hasattr(fontMetrics, "horizontalAdvance"):
        return fontMetrics.horizontalAdvance(text)
    return fontMetrics.width(text)


def setCompletionMode(completer, mode):
    """Compat Qt5/Qt6 pour QCompleter.setCompletionMode (int ou enum)."""
    # En Qt6, l'enum est QCompleter.CompletionMode
    coerced = coerceEnum(QCompleter, "CompletionMode", mode)
    completer.setCompletionMode(coerced)


def addMessageBoxButton(msgBox, text, role):
    """
    Compat Qt5/Qt6 : QMessageBox.addButton(text, role)

    - Qt6 attend QMessageBox.ButtonRole (enum typé)
    - Qt5 a parfois toléré un int
    """
    role = coerceEnum(QMessageBox, "ButtonRole", role)
    return msgBox.addButton(text, role)


def setFocusCompat(widget, arg=None):
    """Compat Qt5/Qt6 pour setFocus (évite setFocus(True/False))."""
    if arg is None or arg is True:
        widget.setFocus()
    elif arg is False:
        widget.clearFocus()
    else:
        widget.setFocus(arg)

# ---------------------------------
# 7) Helpers ciblés pour les flags 
# ----------------------------------

def setAlignment(widget, alignment):
    """
    Compat Qt5/Qt6 pour l'alignement (flags).
    Exemple : Qt.AlignLeft | Qt.AlignTop
    """
    if hasattr(widget, "setAlignment"): widget.setAlignment( coerceFlags(Qt, "AlignmentFlag", alignment))

def setWindowFlags(widget, flags):
    """
    Exemple : Qt.Dialog | Qt.WindowStaysOnTopHint
    """
    widget.setWindowFlags( coerceFlags(Qt, "WindowType", flags))


def setItemFlags(item, flags):
    """
    Compat Qt5/Qt6 pour QTreeWidgetItem, QListWidgetItem, etc.
    """
    if hasattr(item, "setFlags"):
        item.setFlags( coerceFlags(Qt, "ItemFlag", flags))


def setTextInteractionFlags(widget, flags):
    """
    Compat Qt5/Qt6 pour les flags d'interaction texte.
    """
    if hasattr(widget, "setTextInteractionFlags"):
        widget.setTextInteractionFlags( coerceFlags(Qt, "TextInteractionFlag", flags))


def setDockWidgetAreas(dockWidget, areas):
    """
    Compat Qt5/Qt6 pour QDockWidget.setAllowedAreas
    """
    if hasattr(dockWidget, "setAllowedAreas"):
        dockWidget.setAllowedAreas(
            coerceFlags(Qt, "DockWidgetArea", areas)
        )



#-----------------------------
# 8)  Patch exec_ compatibility
#-----------------------------

for _cls in ( QApplication, QDialog, QWizard, QMessageBox, QFileDialog,
    QMenu, QColorDialog, QFontDialog, QInputDialog,):
    _ensureExecUnderscore(_cls)


def _patchSetter(cls, method_name, enumOwner, enumGroupName, arg_index=0):
    """
    Patch un setter Qt pour injecter coerceEnum / coerceFlags
    sur un argument précis.

    - cls : classe Qt exportée (QWidget, QHeaderView, …)
    - method_name : nom de la méthode (str)
    - enumOwner : Qt ou autre owner d’enum
    - enumGroupName : nom du groupe d’enum (str)
    - arg_index : index de l’argument à coerci (par défaut 0)
    """
    method = getattr(cls, method_name, None)
    if method is None: return

    def wrapper(self, *args, **kwargs):
        if len(args) > arg_index:
            args = list(args)
            args[arg_index] = coerceFlags( enumOwner, enumGroupName, args[arg_index],)
            args = tuple(args)
        return method(self, *args, **kwargs)
    setattr(cls, method_name, wrapper)


# QWidget-level patches
_patchSetter(QWidget, "setWindowFlags", Qt, "WindowType")
_patchSetter(QWidget, "setAlignment", Qt, "AlignmentFlag")
_patchSetter(QWidget, "setContextMenuPolicy", Qt, "ContextMenuPolicy")
_patchSetter(QWidget, "setTextInteractionFlags", Qt, "TextInteractionFlag")
_patchSetter(QWidget, "setTextElideMode", Qt, "TextElideMode")
_patchSetter(QWidget, "setLayoutDirection", Qt, "LayoutDirection")

# Layouts & orientation
_patchSetter(QBoxLayout, "setDirection", QBoxLayout, "Direction")
_patchSetter(QAbstractSlider, "setOrientation", Qt, "Orientation")

# Items
_patchSetter(QTreeWidgetItem, "setFlags", Qt, "ItemFlag")
_patchSetter(QListWidgetItem, "setFlags", Qt, "ItemFlag")

# Views & headers
_patchSetter(QHeaderView, "setSortOrder", Qt, "SortOrder")

# Dock widgets
_patchSetter(QDockWidget, "setAllowedAreas", Qt, "DockWidgetArea")

# -----------------------
# 9) Qchart si installe 
# ------------------------

qtCharts = None
def makeLineSeries(name=None, points=None):
    """
    Crée une QLineSeries compatible Qt5/Qt6.
    - name : nom optionnel
    - points : iterable de (x, y)
    """
    if QLineSeries is None: return None
    series = QLineSeries()
    if name: series.setName(str(name))
    if points:
        for x, y in points:
            series.append(float(x), float(y))
    return series

def makeValueAxis( title=None, minimum=None, maximum=None, tickCount=None,):
    """
    Crée un QValueAxis compatible Qt5/Qt6.
    """
    if QValueAxis is None: return None
    axis = QValueAxis()
    if title: axis.setTitleText(str(title))
    if minimum is not None: axis.setMin(float(minimum))
    if maximum is not None: axis.setMax(float(maximum))
    if tickCount is not None: axis.setTickCount(int(tickCount))
    return axis

qtCharts = None
_qtChartsNS = None

try:
    if qtApi == "PySide6":
        from PySide6 import QtCharts as qtCharts
        _qtChartsNS = qtCharts

    elif qtApi == "PyQt6":
        from PyQt6 import QtCharts as qtCharts
        _qtChartsNS = qtCharts

    elif qtApi == "PySide2":
        from PySide2 import QtCharts as qtCharts
        _qtChartsNS = getattr(qtCharts, "QtCharts", qtCharts)

    elif qtApi == "PyQt5":
        from PyQt5 import QtChart as qtCharts
        _qtChartsNS = qtCharts
except Exception:
    qtCharts = None
    _qtChartsNS = None

QChart = _qtChartsNS.QChart if _qtChartsNS and hasattr(_qtChartsNS, "QChart") else None
QChartView = _qtChartsNS.QChartView if _qtChartsNS and hasattr(_qtChartsNS, "QChartView") else None
QLineSeries = _qtChartsNS.QLineSeries if _qtChartsNS and hasattr(_qtChartsNS, "QLineSeries") else None
QScatterSeries = _qtChartsNS.QScatterSeries if _qtChartsNS and hasattr(_qtChartsNS, "QScatterSeries") else None
QSplineSeries = _qtChartsNS.QSplineSeries if _qtChartsNS and hasattr(_qtChartsNS, "QSplineSeries") else None
QValueAxis = _qtChartsNS.QValueAxis if _qtChartsNS and hasattr(_qtChartsNS, "QValueAxis") else None
QDateTimeAxis = _qtChartsNS.QDateTimeAxis if _qtChartsNS and hasattr(_qtChartsNS, "QDateTimeAxis") else None
QCategoryAxis = _qtChartsNS.QCategoryAxis if _qtChartsNS and hasattr(_qtChartsNS, "QCategoryAxis") else None

if qtCharts and QDateTimeAxis:
    _patchSetter(QDateTimeAxis, "setFormat", Qt, "DateFormat")



# ----------
# 10) Main 
# -----------

def _print_help() -> None:
    print(
        """efiAnyQt

Module de compatibilité Qt5 / Qt6 (PyQt / PySide).
La Variable d'environnement  EFICAS_QT_API doit être positionnée et peut valoir PySide6, PyQt6, PySide2 ou PyQt5

Usage :
    import efiAnyQt
    from efiAnyQt import QWidget, Qt, QEvent, signal, ...

Ce module est une librairie runtime.
Il n’exécute aucun code lorsqu’il est lancé en tant que script.
il est accompagné d'un outil  d’analyse statique :
    - efiAnyQtScan.py : détection des usages Qt à risque (Qt5 obsolète, enums invalides, etc.)
et de la directory Tests :
    - Les tests PyTest constituent la référence de validation du module qui testent dans les 4 environnements
la validité des proxies Qt. Pour cela, il faut construire les environnements venv pour les bindings qui ne sont pas ceux du systeme et exporter EnvPath (Par exemple EnvPath=/home/A96028/EnvPython/eficas) et 

Ce module n’est pas destiné à être exécuté directement.
"""
    )


if __name__ == "__main__":
    _print_help()
    sys.exit(0)

# ----------
# 11) __all__ 
# -----------
__all__ = [
    # Proxies d'enums (API centrale)
    "Qt",
    "QEvent",

    # Qt signal/slot/property
    "signal",
    "slot",
    "property",
    "Signal",
    "Slot",
    "Property",


    # QtWidgets
    "QAbstractItemView",
    "QAbstractSlider",
    "QAbstractSpinBox",
    "QApplication",
    "QBoxLayout",
    "QButtonGroup",
    "QCheckBox",
    "QColorDialog",
    "QComboBox",
    "QCompleter",
    "QDialog",
    "QDialogButtonBox",
    "QDockWidget",
    "QDoubleSpinBox",
    "QFileDialog",
    "QFormLayout",
    "QFontDialog",
    "QFrame",
    "QGridLayout",
    "QGroupBox",
    "QHBoxLayout",
    "QHeaderView",
    "QLabel",
    "QInputDialog",
    "QLineEdit",
    "QListView",
    "QListWidgetItem",
    "QMainWindow",
    "QMenu",
    "QMessageBox",
    "QPlainTextEdit",
    "QProgressBar",
    "QPushButton",
    "QRadioButton",
    "QScrollArea",
    "QScrollBar",
    "QSizePolicy",
    "QSlider",
    "QSpacerItem",
    "QSpinBox",
    "QSplitter",
    "QStatusBar",
    "QTabWidget",
    "QTableView",
    "QTableWidget",
    "QTableWidgetItem",
    "QTextEdit",
    "QToolButton",
    "QToolTip",
    "QTreeView",
    "QTreeWidget",
    "QTreeWidgetItem",
    "QVBoxLayout",
    "QWidget",
    "QWizard",


    # QAction (QtGui / QtWidgets selon version)
    "QAction",

    # QtGui
    "QBrush",
    "QColor",
    "QFont",
    "QFontInfo",
    "QFontMetrics",
    "QIcon",
    "QPalette",
    "QPixmap",

    # QtCore
    "QDate",
    "QDir",
    "QFileInfo",
    "QObject",
    "QProcess",
    "QProcessEnvironment",
    "QRect",
    "QSize",
    "QTimer",
    "QVariant",

    # QtCharts (optionnels)
    "QChart",
    "QChartView",
    "QLineSeries",
    "QValueAxis",
    "QScatterSeries",
    "QSplineSeries",
    "QDateTimeAxis",
    "QCategoryAxis",
]
