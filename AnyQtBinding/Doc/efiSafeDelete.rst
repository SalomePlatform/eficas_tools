efiSafeDelete — Gestion explicite de la durée de vie des widgets Qt
===================================================================

Gestion de la destruction des objets Qt (Qt6 / PySide6)
-------------------------------------------------------

En Qt6, et plus particulièrement avec PySide6, la gestion de la durée de vie
des objets Qt repose principalement sur le **parentage C++** et la destruction
automatique côté Qt, et non sur le ramasse-miettes Python. La suppression d’un
objet Qt (via ``deleteLater`` ou la destruction du parent) entraîne la libération
de l’objet C++ sous-jacent, tandis que l’objet Python peut continuer d’exister
temporairement comme *wrapper invalide*.

Dans ce contexte, il est **fortement déconseillé de surcharger la méthode
``__del__``** des classes Qt. Cette méthode est appelée par le garbage collector
Python à un moment non déterministe, potentiellement après que l’objet C++
a déjà été détruit par Qt. Une surcharge de ``__del__`` peut donc provoquer
des accès à des objets natifs invalides, des doubles destructions ou des
segmentation faults.

Il faut donc : 
- s’appuyer sur le parentage Qt pour la destruction
- utiliser ``deleteLater()`` lorsque nécessaire
- connecter la logique de nettoyage explicite à des signaux Qt (par exemple ``destroyed(QObject*)``)

Ce comportement est plus strict en Qt6 / PySide6 qu’en Qt5, où certains usages
impropres de ``__del__`` pouvaient fonctionner sans erreur apparente.

De plus, Un widget Qt créé sans parent n’est pas détruit automatiquement, ce qui peut entraîner des fuites mémoire, une durée de vie incohérente côté C++ et des comportements indéfinis lors de la fermeture de l’application

Aussi pour essayer de remédier à ces problèmes, le script efiSafeDelete.py fournit : 

safeDelete
----------

La fonction ``safeDelete(widget)`` fournit un moyen portable de demander la destruction d’un objet Qt.
Elle encapsule l’usage de ``deleteLater()`` et remplace les pratiques dangereuses telles que ``del widget`` ou la suppression implicite de références Python.
Cette fonction ne détruit jamais immédiatement l’objet et respecte la destruction via la boucle d’événements.
Elle peut être utilisée pour rendre explicite l’intention de destruction et éviter des erreurs de gestion de durée de vie.


findOrphanWidgets
-----------------

La fonction ``findOrphanWidgets(rootWidget)`` parcourt l’arbre des ``QWidget`` descendants à partir d’un widget racine donné et identifie les widgets qui n’ont pas de parent Qt.
Ces widgets sont dits *orphelins* du point de vue de Qt, ce qui correspond presque toujours à une erreur et risque de retarder la destruction.
La fonction se limite volontairement aux ``QWidget`` et ignore les autres ``QObject`` (layouts, actions, timers, etc.), car les règles de parentage et de durée de vie ne s’ appliquent pas de la même manière.
Elle ne modifie jamais l’arbre de widgets et se contente de fournir un diagnostic.

checkWidgetOwnership
--------------------

La fonction ``checkWidgetOwnership(rootWidget)`` réalise un diagnostic global de cohérence du parentage Qt à partir d’un widget racine.
Elle combine l’analyse des widgets orphelins et des règles simples de cohérence de durée de vie (par exemple, éviter qu’un widget interne soit rattaché trop haut dans la hiérarchie).
Cette fonction est destinée à être appelée une seule fois.
En cas d’incohérence détectée, elle signale clairement les widgets concernés.

Le module est ainsi conçu comme un outil de diagnostic explicite, à intégrer une fois dans le code applicatif pour pouvoir détecter d'éventuels problèmes de fuite mémoire.
