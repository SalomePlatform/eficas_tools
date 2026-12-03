efiAnyQt
========

Le module ``efiAnyQt`` constitue le cœur de la couche de compatibilité à l'exécution.
En centralisant les différences, il  rend le code applicatif aussi neutre que possible vis‑à‑vis
du binding choisi, sans imposer de refonte de l’architecture ni multiplier les
conditions spécifiques dans le code métier.
efiAnyQt est écrit comme une **couche fine et explicite**.  Il ne s’agit pas d’un wrapper complet de Qt, mais d’un point
de convergence où les différences entre bindings sont traitées une seule fois.


Principe de efiAnyQt
---------------------

L’utilisation de efiAnyQt repose sur le principe suivant : le code  importe Qt via efiAnyQt et non directement 
depuis PyQt ou PySide.
En revanche,  aucune autre ligne ne doit être modifiée.  
Concrètement, les classes, objets et constantes Qt utilisés par l’application doivent être importés depuis AnyQtBinding qui expose toutes les classes et méthodes d'efiAnyQt. 
Le module se charge de sélectionner dynamiquement le binding disponible et d'appeler  l'API.

L’exemple suivant illustre à la fois une différence majeure entre Qt5 et Qt6 (gestion des enums) et une différence entre bindings PyQt et PySide (déclaration des signaux), toutes deux prises en charge de manière transparente par efiAnyQt.

Voici un exemple typique.

**Code spécifique Qt5**

.. code-block:: python

   from PyQt5.QtWidgets import QWidget
   from PyQt5.QtCore import QEvent
   class MyWidget(QWidget):
       def event(self, event):
           if event.type() == QEvent.MouseButtonPress:
               print("mouse pressed (Qt5)")
           return super().event(event)


**Code spécifique Qt6**

.. code-block:: python

   from PyQt6.QtWidgets import QWidget
   from PyQt6.QtCore import QEvent
   class MyWidget(QWidget):
       def event(self, event):
           if event.type() == QEvent.Type.MouseButtonPress:
               print("mouse pressed (Qt6)")
           return super().event(event)

Grâce à **efiAnyQt**, il est possible d’écrire un seul code compatible avec Qt5 et Qt6 **et** PyQt et PySide sans avoir à modifier l’écriture des enums.

Les deux formes ``QEvent.MouseButtonPress`` (Qt5)
et ``QEvent.Type.MouseButtonPress`` (Qt6)
sont acceptées et considérées comme strictement équivalentes.


.. code-block:: python

   from AnyQtBindingQt import QWidget, QEvent
   class MyWidget(QWidget):
       def event(self, event):
           if event.type() == QEvent.MouseButtonPress:
               print("mouse pressed (Qt5 style)")
           if event.type() == QEvent.Type.MouseButtonPress:
               print("mouse pressed (Qt6 style)")
           return super().event(event)


Dans cet exemple, le même code peut être exécuté indifféremment avec PyQt5,
PyQt6, PySide2 ou PySide6, sans autre modification du code source que la ligne d'import.

.. admonition:: Une seule modification

      Seul le changement d'import est obligatoire ::
      from PyQt6.QtWidgets import QWidget
      from PyQt5.QtWidgets import QWidget

      sont remplacés par ::
      **from AnyBindingQt import QWidget**

Le module ``efiAnyQt`` peut être utilisé **via le package**
``AnyQtBinding`` et même si il peut être importé directement comme un module isolé.

Le fichier ``AnyQtBinding/__init__.py`` contient les instructions suivantes :

.. code-block:: python

    from .efiAnyQt import *
    import sys as _sys
    _sys.modules.setdefault("efiAnyQt", _sys.modules[__name__])

Utilisation
-----------

efiAnyQt sélectionne le binding Qt à l’import du module. Cette sélection
s’effectue en fonction des bibliothèques disponibles dans l’environnement Python
et peut être éventuellement être forcée en utilisant la variable d'environnement : **EFICAS_QT_API**

.. code-block:: python

   export  EFICAS_QT_API='pyqt6'
   le code s execute dans l environnement pyqt6
   
ou

.. code-block:: python

   preference = os.environ.get( "EFICAS_QT_API", "pyside6,pyqt6,pyside2,pyqt5",).lower().split(",")
   le code s execute dans le premier environnement disponible dans l'ordre pyside6 ,pyqt6 ,pyside2, pyqt5


Une fois le binding choisi, efiAnyQt expose :

- les classes Qt les plus couramment utilisées (QApplication, QWidget, QObject, QEvent, etc.) ;
- des proxies (Qt, QEvent) permettant un accès uniforme aux constantes et enums entre Qt5 et Qt6 ;
- des alias et helpers (signal, slot, property) homogènes entre PyQt et PySide ;
- des fonctions utilitaires destinées à lisser les différences d’API entre Qt5 et Qt6.

efiAnyQt ne fait aucun contrôle ou diagnostic automatiquement. Les outils de vérification et d'aide sont les scripts **efiAnyQtScan** et **efiSafeDelete**.




.. admonition:: efiAnyQt

   **Le cœur de la couche de compatibilité à l’exécution**

   - Centralise les différences entre **Qt5 et Qt6** ainsi qu’entre **PyQt et PySide**
   - Permet d’écrire un **code applicatif neutre vis‑à‑vis du binding**, sans
     refonte de l’architecture
   - Prend en charge de manière transparente les **enums, signaux, proxies et helpers**
     spécifiques aux différentes API Qt
   - Repose sur un principe simple : **une seule modification du code**, la ligne
     d’import, le reste demeurant inchangé

