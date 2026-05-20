# -*- coding: utf-8 -*-
# Copyright (C) 2007 - 2026   EDF R&D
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
efiAnyUi
========
Import dynamique des modules générés par pyuic (Ui_*) depuis :
UiQT5 / UiQT6 / UiPySide2 / UiPySide6

Politique : pas d'auto-détection.
On importe un module et on récupère une classe Ui_* explicitement.
"""

import os
from importlib import import_module
from AnyQtBinding.efiAnyQt import qtApi


_uiPackageByQtApi = {
    "PyQt5":   "Ui.UiQT5",
    "PyQt6":   "Ui.UiQT6",
    "PySide2": "Ui.UiPySide2",
    "PySide6": "Ui.UiPySide6",
}


def uiPackage():
    """
    Retourne le package UI à utiliser selon le binding Qt.
    Override possible via EFICAS_UI_API (debug/CI).
    """
    forced = os.environ.get("EFICAS_UI_API", "").strip()
    if forced:
        return forced

    pkg = _uiPackageByQtApi.get(qtApi)
    if not pkg:
        pkg = "Ui.UiQT5"
    return pkg

class UiSingleton:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init()
        return cls._instance

    def _init(self):
        self.pkg = uiPackage()


def getUiClass(moduleName, className):
    """
    Exemple:
        Ui_WidgetSimpBase = getUiClass("desWidgetSimpBase", "Ui_WidgetSimpBase")
    """
    pkg = UiSingleton().pkg
    mod = import_module(f"{pkg}.{moduleName}")
    return getattr(mod, className)
