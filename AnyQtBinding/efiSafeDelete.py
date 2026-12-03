def safeDelete(obj):
    """
    Supprime un QObject de manière sûre et portable (Qt5 / Qt6, PyQt / PySide).

    - Ne détruit jamais immédiatement
    - Utilise deleteLater() (modèle Qt correct)
    - Remplace les usages dangereux de `del`
    """
    if obj is None:
        return

    # QObject / QWidget : destruction sûre via Qt
    deleteLater = getattr(obj, "deleteLater", None)
    if callable(deleteLater):
        deleteLater()

def findOrphanWidgets(rootWidget, allowedTopLevels=(), debug = False):
    from AnyQtBinding.efiAnyQt import QWidget 
    from AnyQtBinding.efiAnyQt import QObject 
    orphans = []

    def _walk(widget):
        for child in widget.findChildren(QWidget):
            try:
                parent = QObject.parent(child)
                if debug : print ('child', child, ' a pour parent ', parent)
            except RuntimeError:
                continue

            if parent is None and child not in allowedTopLevels:
                orphans.append(child)

            _walk(child)

    _walk(rootWidget)
    print (orphans)
    return orphans


def checkWidgetOwnership(root, *, allowDialogs=True):
    for w in findOrphanWidgets(root):
        if allowDialogs and isinstance(w, QDialog):
            continue
        raise RuntimeError(f"Widget sans parent Qt: {w}")

def _print_help():
    print(
        """efiSafeDelete — Diagnostic de cohérence du parentage Qt

Objectif
--------
efiSafeDelete fournit des outils de diagnostic pour analyser la cohérence
du parentage Qt des QWidget dans une application.

Il permet de détecter des erreurs structurelles liées à la durée de vie
des widgets (ownership Qt), qui peuvent rester silencieuses mais provoquer
des fuites, des comportements erratiques ou des erreurs à la destruction.

Ce module n'altère PAS le comportement de Qt.
Il ne corrige PAS automatiquement les problèmes détectés.
Il signale des incohérences afin qu'elles soient corrigées à la source.


Principes vérifiés
------------------
Les diagnostics reposent sur des règles Qt générales :

1. Tout QWidget interne doit avoir un parent Qt explicite.
2. Le parent Qt représente la durée de vie logique du widget.
3. Un widget ne doit pas vivre plus longtemps que ce qu’il représente.
4. Les layouts ne définissent pas le parent mémoire.
5. Les widgets sans parent (hors top-level volontaire) sont des erreurs.
6. Les widgets attachés trop haut dans la hiérarchie sont suspects.


Fonctions principales
---------------------
- safeDelete(widget)
    Destruction explicite et sûre d’un QObject via deleteLater().
    À utiliser à la place de `del widget`.

- findOrphanWidgets(rootWidget)
    Parcourt l’arbre des QWidget à partir de rootWidget et retourne
    les widgets sans parent Qt.

- checkWidgetOwnership(rootWidget)
    Vérifie la cohérence globale du parentage Qt à partir de rootWidget.
    Signale les incohérences détectées.

    Cette fonction est destinée à être appelée une seule fois,
    lorsque l’arbre de widgets est stable.


Choix du point d’appel
---------------------
Le diagnostic doit être exécuté lorsque la structure de l’interface
est complètement construite et ne doit plus évoluer immédiatement.

Exemples de moments appropriés :
    - après la construction dynamique de l’interface
    - après l’application d’un catalogue ou d’une configuration
    - juste avant ou juste après l’affichage d’une fenêtre
    - avant la première interaction utilisateur

Le point d’appel dépend de l’architecture de l’application.


Limitations connues
-------------------
- Les fenêtres et dialogues top-level peuvent légitimement ne pas avoir de parent.
- Les objets non QWidget (QAction, QLayout, QTimer, etc.) ne sont pas analysés.
- Le module n’a aucune connaissance du métier de l’application.


Philosophie
-----------
Qt gère la durée de vie des objets via le parentage et la boucle d’événements.
efiSafeDelete rend explicites des erreurs structurelles liées à ce modèle,
sans chercher à les masquer ou à les corriger implicitement.

Pour corriger une alerte :
    - définir explicitement le parent à la construction du widget
    - ou rattacher le widget au bon conteneur logique


Usage
-----
Ce module est destiné à être importé depuis le code applicatif :

    from efiSafeDelete import safeDelete, checkWidgetOwnership
"""
    )

if __name__ == "__main__":
    _print_help()

