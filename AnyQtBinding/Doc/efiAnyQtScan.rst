efiAnyQtScan – Rapport d’analyse de compatibilité Qt
====================================================

L’objectif principal de l'outil est de détecter des **usages obsolètes** dans le cadre d’une migration de Qt5 vers Qt6.
Il effectue  une inspection syntaxique de source pour détecter  des motifs connus.
Autrement dit, l’analyse repose sur  La lecture de fichiers ``.py`` et l’application de règles basées sur des expressions régulières pour identifier les signatures Qt problématiques en Qt6.  Un rapport est généré qui liste des alertes (hazards).

Chaque "problème" détecté est représenté par un diagnostic comprenant :
  * **Fichier** : Chemin du fichier analysé.
  * **Ligne** :  Numéro de ligne concerné (si disponible).
  * **Pattern**:  Motif ou signature reconnue.
  * **Message**: Explication du problème et recommandation.

.. admonition:: Exemple de diagnostic

   .. code-block:: text

    fichier.py:42
      Pattern : QAbstractItemView.SelectRows
      Message : Enum Qt5 obsolète. Utiliser QAbstractItemView.SelectionBehavior.SelectRows


Catégories de diagnostics
-------------------------

Enums Qt5 obsolètes
~~~~~~~~~~~~~~~~~~~

Détection de constantes Qt5 supprimées ou déplacées en Qt6.

::

    * QMessageBox.AcceptRole
    * QAbstractItemView.SelectRows
    * Qt.SingleSelection


En Qt6, ces valeurs sont généralement accessibles via des **enum classes** spécifiques, par exemple :

::

    QMessageBox.ButtonRole.AcceptRole


Accès incorrect aux enums Qt6
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

En Qt6, les enums sont **typés** et ne doivent plus être  accédés via des instances ou manipulés comme des entiers non typés.

::

  * instance.SingleSelection
  * int(Qt.SomeEnum)


Passage de valeurs entières brutes
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Le rapport signale l’utilisation de valeurs numériques là où Qt6 attend des enums explicites.

::

    setSelectionMode(2)
    setFocusPolicy(1)
    QBoxLayout(0)

Ces appels doivent être remplacés par :

::

    setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    QBoxLayout(QBoxLayout.Direction.TopToBottom)


Analyse des imports internes
----------------------------

Le rapport peut également inclure des diagnostics liés aux imports :

::

   imports depuis un module donné (ex. ``efiAnyQt``)
   symboles importés mais non réexportés
   incohérences entre déclarations et implémentation réelle

Exemple :

::

    from efiAnyQt import MissingSymbol

Signalé si ``MissingSymbol`` n’est pas exporté par le module cible (ex. ``efiAnyQt``), ce qui permet de le compléter.


