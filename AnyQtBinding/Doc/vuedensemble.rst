Articulation efiAnyQt et efiAnyUi 
=================================

Vue d’ensemble
--------------

::

    +----------------------------+
    |        efiAnyQt            |
    |----------------------------|
    | - Détection du binding Qt  |
    | - Définition de ``qtApi``  |
    | - Exposition qtCore,       |
    |   qtGui, qtWidgets         |
    +-------------+--------------+
                  |
                  | import
                  |
    +-------------v--------------+
    |        efiAnyUi            |
    |----------------------------|
    | - Map qtApi → package UI   |
    |   (UiQT5, UiQT6, …)        |
    | - Import dynamique des     |
    |   modules ``Ui_*``         |
    +-------------+--------------+
                  |
                  | utilisé par
                  |
    +-------------v--------------+
    |   Code applicatif          |
    |   (widgets métier)         |
    |----------------------------|
    | - N’importe que via        |
    |   efiAnyQt et efiAnyUi     |
    +----------------------------+


#. ``efiAnyQt`` sélectionne le binding Qt disponible et expose une API unifiée.
#. ``efiAnyUi`` utilise ``qtApi`` pour choisir le bon package d’UI.
#. Le code applicatif instancie les widgets sans dépendre du binding Qt ni du
   package UI concret.

