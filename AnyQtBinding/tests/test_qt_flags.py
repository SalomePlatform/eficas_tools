from efiAnyQt import ( Qt, QLabel, QWidget, QTreeWidgetItem, QDockWidget, setAlignment, setWindowFlags, setItemFlags, setTextInteractionFlags, setDockWidgetAreas,)
# -------------------------------------------------
# helper local Qt5 / Qt6
# -------------------------------------------------

def _enum_to_int(e):
    """Retourne une valeur int portable Qt5 / Qt6."""
    return e.value if hasattr(e, "value") else int(e)


# -------------------------------------------------
# setAlignment
# -------------------------------------------------

def test_setAlignment():
    label = QLabel("test")

    flags = Qt.AlignLeft | Qt.AlignTop
    setAlignment(label, flags)

    value = label.alignment()

    v = _enum_to_int(value)
    assert v & _enum_to_int(Qt.AlignLeft)
    assert v & _enum_to_int(Qt.AlignTop)


# -------------------------------------------------
# setWindowFlags
# -------------------------------------------------

def test_setWindowFlags():
    widget = QWidget()

    flags = Qt.Dialog | Qt.WindowStaysOnTopHint
    setWindowFlags(widget, flags)

    value = widget.windowFlags()

    v = _enum_to_int(value)
    assert v & _enum_to_int(Qt.Dialog)
    assert v & _enum_to_int(Qt.WindowStaysOnTopHint)


# -------------------------------------------------
# setItemFlags
# -------------------------------------------------

def test_setItemFlags():
    item = QTreeWidgetItem()

    flags = Qt.ItemIsEnabled | Qt.ItemIsSelectable
    setItemFlags(item, flags)

    value = item.flags()

    v = _enum_to_int(value)
    assert v & _enum_to_int(Qt.ItemIsEnabled)
    assert v & _enum_to_int(Qt.ItemIsSelectable)


# -------------------------------------------------
# setTextInteractionFlags
# -------------------------------------------------

def test_setTextInteractionFlags():
    label = QLabel("test")

    flags = Qt.TextSelectableByMouse | Qt.TextSelectableByKeyboard
    setTextInteractionFlags(label, flags)

    value = label.textInteractionFlags()

    v = _enum_to_int(value)
    assert v & _enum_to_int(Qt.TextSelectableByMouse)
    assert v & _enum_to_int(Qt.TextSelectableByKeyboard)


# -------------------------------------------------
# setDockWidgetAreas
# -------------------------------------------------

def test_setDockWidgetAreas():
    dock = QDockWidget("dock")

    areas = Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea
    setDockWidgetAreas(dock, areas)

    value = dock.allowedAreas()

    v = _enum_to_int(value)
    assert v & _enum_to_int(Qt.LeftDockWidgetArea)
    assert v & _enum_to_int(Qt.RightDockWidgetArea)
