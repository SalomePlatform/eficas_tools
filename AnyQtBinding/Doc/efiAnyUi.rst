efiAnyUi
========

Le package ``efiAnyUi`` fournit un mécanisme unifié pour charger dynamiquement
les interfaces graphiques générées par ``pyuic`` (classes ``Ui_*``), tout en
restant indépendant du binding Qt utilisé.

Son rôle est de :

  * sélectionner automatiquement le package d’UI approprié (``UiQT5``, ``UiQT6``, ``UiPySide2`` ou ``UiPySide6``), en fonction du binding Qt actif ;
  * importer explicitement un module d’UI et récupérer la classe ``Ui_*`` correspondante ;
  * garantir l’absence de dépendance directe du code applicatif vers un binding Qt ou un package d’UI spécifique.

Le choix du package d’UI repose sur la valeur de ``qtApi`` fournie par
``efiAnyQt``. Il peut être surchargé à des fins de test ou d’intégration
continue via la variable d’environnement ``EFICAS_UI_API``.

.. code-block:: python

    from InterfaceGUI.AnyBinding.efiAnyQt import qtWidgets
    from InterfaceGUI.AnyBinding.efiAnyUi import getUiClass


    class WidgetSimpBase(qtWidgets.QWidget):
        def __init__(self, parent=None):
            super().__init__(parent)

            UiClass = getUiClass(
                moduleName="desWidgetSimpBase",
                className="Ui_WidgetSimpBase"
            )

            self.ui = UiClass()
            self.ui.setupUi(self)


.. admonition:: efiAnyUi

   **La couche d'adaptation entre les UI générées et le code**

   - charge dynamiquement les classes ``Ui_*`` générées par  ``pyuic``
   - identifie le  binding Qt actif grâce à ``efiAnyQt``

