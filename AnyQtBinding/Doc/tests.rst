Makefile de tests Qt
====================

Ce Makefile permet d’exécuter la suite de tests pytest avec
différents bindings Qt (PySide2, PyQt5, PySide6, PyQt6), chacun dans
son environnement virtuel dédié.

Pour cela il faut export 2 variables :

**EnvPath**

``EnvPath`` pointe vers le répertoire contenant les virtualenvs Qt.

  export EnvPath=/home/user/EnvPython/eficas

  Structure attendue::

    $EnvPath/
      ├── PySide2/bin/python
      ├── PyQt5/bin/python
      ├── PySide6/bin/python
      └── PyQt6/bin/python

  Si un interpréteur n’est pas trouvé, le ``python`` système est utilisé.

**PROJECT_ROOT**

  ``PROJECT_ROOT`` désigne la racine du projet au-dessus du package ``AnyQtBinding``.
    PROJECT_ROOT =/home/user/Eficas

Les cibles sont les suivantes :

  **all** ::
    Lance les tests pour pyside2 / pyqt5 / pyside6 / pyqt6.

  **pyside2 / pyqt5 / pyside6 / pyqt6** ::
    Exécute les tests avec un binding Qt spécifique.
    Exemples::
    make pyqt5

  **scan**
    Exécute uniquement le test de scan des sources avec le python du système::
    make scan

