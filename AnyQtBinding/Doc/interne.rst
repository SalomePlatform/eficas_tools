Mecanismes internes
====================

la couche d’abstraction gère :

- la gestion avancée des enums et flags
- le proxy d’enums générique
- le ré-export contrôlé des classes Qt
- les helpers et patchs automatiques assurant la compatibilité Qt5 / Qt6

Proxy générique des enums Qt
----------------------------

Qt5 et Qt6 exposent les enums avec des modèles incompatibles :

- Qt5 : enums plats accessibles directement sur la classe
- Qt6 : enums typés regroupés dans des sous-classes explicites

``efiAnyQt`` introduit un **proxy générique d’enums** par la classe interne
``_EnumProxy``.

Deux proxies principaux sont exposés publiquement :

- ``Qt``      → proxy vers ``qtCore.Qt``
- ``QEvent``  → proxy vers ``qtCore.QEvent``

Ce proxy permet de supporter simultanément :

- ``Qt.AlignLeft``
- ``Qt.AlignmentFlag.AlignLeft``
- ``QEvent.KeyPress``
- ``QEvent.Type.KeyPress``

Mécanisme
~~~~~~~~~

Lors d’un accès ``Qt.X`` :

1. Recherche dans un cache interne
2. Recherche dans les groupes d’enums Qt6 connus
3. Fallback vers l’attribut direct (style Qt5)
4. Mise en cache négative en cas d’échec

Groupes d’enums supportés
-------------------------

Les groupes d’enums Qt6 pris en charge explicitement incluent notamment :

- Core :
  ``Type``, ``TimerType``, ``FocusReason``, ``GlobalColor``
- Entrées utilisateur :
  ``KeyboardModifier``, ``MouseButton``
- Layout et texte :
  ``AlignmentFlag``, ``TextElideMode``, ``LayoutDirection``
- Vues et modèles :
  ``SelectionMode``, ``EditTrigger``, ``SortOrder``
- Fenêtres :
  ``WindowType``, ``WindowFlags``, ``WindowState``
- Événements :
  ``EventPriority``, ``ShortcutContext``
- Widgets divers :
  ``MenuRole``, ``ButtonRole``, ``CompletionMode``

Cette liste est centralisée dans ``ENUM_GROUPS`` et peut être étendue.

Gestion des enums typés et coercition
-------------------------------------

Qt6 impose l’utilisation d’enums typés, alors que Qt5 acceptait couramment
des ``int``.

Deux fonctions génériques sont fournies :

``coerceEnum(enumOwner, enumGroupName, value)``
    Convertit un entier legacy en enum Qt6 s’il est requis.

``coerceFlags(enumOwner, enumGroupName, value)``
    Convertit une combinaison de flags (ex : ``Qt.AlignLeft | Qt.AlignTop``)
    vers un flag typé Qt6.

Ces fonctions sont **tolérantes** :
si le groupe d’enum n’existe pas, la valeur est retournée telle quelle.

Combinaison de flags Qt
------------------------

Les flags Qt sont souvent combinés avec OR binaire :

::

    Qt.AlignLeft | Qt.AlignTop

En Qt6, ces combinaisons doivent être des instances de ``QFlags`` typées
(``Qt.AlignmentFlag`` par exemple).

``efiAnyQt`` assure :

- la compatibilité des combinaisons 
- leur conversion automatique quand c'est nécessaire

Exemples de flags gérés :

- ``Qt.AlignmentFlag``
- ``Qt.WindowType``
- ``Qt.ItemFlag``
- ``Qt.TextInteractionFlag``
- ``Qt.DockWidgetArea``

les Helpers dédiés utilisent systématiquement ``coerceFlags``.

Ré-export contrôlé des classes Qt
---------------------------------

``efiAnyQt`` ne ré-exporte **pas l’intégralité de Qt**, mais uniquement la sélection suivante:

QtWidgets ré-exportés
~~~~~~~~~~~~~~~~~~~~~

- ``QAbstractItemView``
- ``QAbstractSlider``
- ``QAbstractSpinBox``
- ``QApplication``
- ``QBoxLayout``
- ``QButtonGroup``
- ``QCheckBox``
- ``QColorDialog``
- ``QComboBox``
- ``QCompleter``
- ``QDialog``
- ``QDialogButtonBox``
- ``QDockWidget``
- ``QDoubleSpinBox``
- ``QFileDialog``
- ``QFormLayout``
- ``QFrame``
- ``QGridLayout``
- ``QGroupBox``
- ``QHBoxLayout``
- ``QHeaderView``
- ``QInputDialog``
- ``QLabel``
- ``QLineEdit``
- ``QListView``
- ``QListWidgetItem``
- ``QMainWindow``
- ``QMenu``
- ``QMessageBox``
- ``QPlainTextEdit``
- ``QProgressBar``
- ``QPushButton``
- ``QRadioButton``
- ``QScrollArea``
- ``QScrollBar``
- ``QSizePolicy``
- ``QSlider``
- ``QSpacerItem``
- ``QSpinBox``
- ``QSplitter``
- ``QStatusBar``
- ``QTabWidget``
- ``QTableView``
- ``QTableWidget``
- ``QTableWidgetItem``
- ``QTextEdit``
- ``QToolButton``
- ``QToolTip``
- ``QTreeView``
- ``QTreeWidget``
- ``QTreeWidgetItem``
- ``QVBoxLayout``
- ``QWidget``
- ``QWizard``

QAction
~~~~~~~

``QAction`` est ré-exportée depuis :

- ``QtGui`` en Qt6
- ``QtWidgets`` en Qt5

Le module effectue une détection dynamique.

QtGui ré-exportés
~~~~~~~~~~~~~~~~~

- ``QBrush``
- ``QColor``
- ``QFont``
- ``QFontInfo``
- ``QFontMetrics``
- ``QIcon``
- ``QPalette``
- ``QPainter``
- ``QPen``
- ``QPixmap``

QtCore ré-exportés
~~~~~~~~~~~~~~~~~~

- ``QDate``
- ``QDateTime``
- ``QDir``
- ``QFileInfo``
- ``QObject``
- ``QProcess``
- ``QProcessEnvironment``
- ``QRect``
- ``QSize``
- ``QTimer``
- ``QVariant``

Compatibilité ``exec`` / ``exec_``
----------------------------------

Qt6 remplace ``exec_`` par ``exec``.

``efiAnyQt`` applique dynamiquement :

- création de ``exec_`` si seul ``exec`` existe
- création de ``exec`` si seul ``exec_`` existe

Classes concernées :

- ``QApplication``
- ``QDialog``
- ``QWizard``
- ``QMessageBox``
- ``QFileDialog``
- ``QMenu``
- ``QColorDialog``
- ``QFontDialog``
- ``QInputDialog``

Helpers ciblés pour widgets
---------------------------

Des helpers spécifiques encapsulent les coercitions d’enums, par exemple :

- ``setSelectionMode()``
- ``setSelectionBehavior()``
- ``setDragDropMode()``
- ``setEditTriggers()``
- ``setViewMode()``
- ``setSectionResizeMode()``
- ``setContextMenuPolicy()``
- ``setAlignment()``
- ``setWindowFlags()``
- ``setItemFlags()``
- ``setTextInteractionFlags()``


Patch automatique des setters Qt
--------------------------------

Certains setters Qt sont automatiquement patchés afin d’intégrer
``coerceEnum`` ou ``coerceFlags`` sans modifier le code appelant.

Exemples :

- ``QWidget.setWindowFlags``
- ``QWidget.setAlignment``
- ``QWidget.setContextMenuPolicy``
- ``QAbstractSlider.setOrientation``
- ``QTreeWidgetItem.setFlags``
- ``QHeaderView.setSortOrder``
- ``QDockWidget.setAllowedAreas``



