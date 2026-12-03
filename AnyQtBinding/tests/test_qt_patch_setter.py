from efiAnyQt import ( Qt, QWidget, QLabel, QTreeWidgetItem, QDockWidget,)
# -------------------------------------------------
# helper local Qt5 / Qt6
# -------------------------------------------------

def _enum_to_int(e):
    """Retourne une valeur int portable Qt5 / Qt6."""
    return e.value if hasattr(e, "value") else int(e)


# -------------------------------------------------
# patch: setWindowFlags
# -------------------------------------------------

def test_patch_setWindowFlags():
    w = QWidget()
    w.setWindowFlags(Qt.Dialog | Qt.WindowStaysOnTopHint)

    flags = w.windowFlags()
    v = _enum_to_int(flags)

    assert v & _enum_to_int(Qt.Dialog)
    assert v & _enum_to_int(Qt.WindowStaysOnTopHint)


# -------------------------------------------------
# patch: setAlignment
# -------------------------------------------------

def test_patch_setAlignment():
    label = QLabel("test")
    label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    a = label.alignment()
    v = _enum_to_int(a)

    assert v & _enum_to_int(Qt.AlignLeft)
    assert v & _enum_to_int(Qt.AlignVCenter)


# -------------------------------------------------
# patch: setItemFlags (QTreeWidgetItem)
# -------------------------------------------------

def test_patch_setItemFlags_treewidgetitem():
    item = QTreeWidgetItem()
    item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)

    f = item.flags()
    v = _enum_to_int(f)

    assert v & _enum_to_int(Qt.ItemIsEnabled)
    assert v & _enum_to_int(Qt.ItemIsSelectable)


# -------------------------------------------------
# patch: setTextInteractionFlags
# -------------------------------------------------

def test_patch_setTextInteractionFlags():
    label = QLabel("test")
    label.setTextInteractionFlags(Qt.TextSelectableByMouse)

    flags = label.textInteractionFlags()
    v = _enum_to_int(flags)

    assert v & _enum_to_int(Qt.TextSelectableByMouse)


# -------------------------------------------------
# patch: setDockWidgetAreas
# -------------------------------------------------

def test_patch_setDockWidgetAreas():
    dock = QDockWidget()
    dock.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)

    areas = dock.allowedAreas()
    v = _enum_to_int(areas)

    assert v & _enum_to_int(Qt.LeftDockWidgetArea)
    assert v & _enum_to_int(Qt.RightDockWidgetArea)
