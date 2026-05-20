Introduction générale
=====================

Le package ``efiAnyBinding`` a pour objectif principal de permettre l’écriture
d’un **code Qt unique**, indépendant du binding et de la version de Qt utilisée,
et exécutable indifféremment avec **Qt5 ou Qt6**, **PyQt ou PySide**.
Il fournit une couche d’abstraction  qui rend transparentes les principales différences
structurelles et syntaxiques entre ces bindings. 
Autrment dit, le but est  de permettre à un même code applicatif de fonctionner 
sur plusieurs environnements Qt. EN effet, sans utiliser une telle surcouche :

  - Les écarts entre Qt5 et Qt6 (en particulier sur les enums, les signatures, les objets proxy et la gestion de durée de vie) rendent obligatoires la maintenance de plusieurs branches de code. 
  - Les différences de licences (GPL ou LGPL) entre PySide et QT  peuvent influer sur le choix du binding.
  - La montée de version entre QT5 et QT6 pourra être plus progressive.

Un principe fondamental guide l’ensemble du package : modifier le moins possible le code source.

``efiAnyBinding`` repond à ce besoin de souplesse pour Eficas. Il centralise les adaptations nécessaires à ce code  dans un paquet qui
pourra être complété et utilisé par d'autres codes. Il est probable qu'il couvre les besoins les plus courants.

Le paquet est organisé en modules aux responsabilités distinctes  :
  - ``efiAnyQt`` fournit la couche de compatibilité.
  - ``efiAnyUi`` propose une fonction pour detecter le binding à utiliser et le chargement des widgets générées à partir des .ui selon ce binding.
  - ``efiSafeDelete`` analyse dynamiquement le code pour détecter les widgets pour lesquelles la gestion de la durée de vie n'est pas adéquate. 
  - ``efiAnyQtScan`` analyse statiquement le code source afin de détecter des usages à risque ou non portables. 

Les deux premiers modules sont utilisés par le code lui-même. Les deux derniers sont à usage unique pour permettre une amélioration du code.

.. admonition:: Résumé

   *Une couche d’abstraction pour la portabilité des applications Qt*

   - Permet de développer un **code Qt unique** compatible avec **Qt5 et Qt6**,
     **PyQt et PySide**
   - Masque les divergences **techniques et de licences** entre bindings
   - Facilite une **transition progressive et maîtrisée** entre les versions de Qt
   - Intègre des **outils d’analyse** pour améliorer la **robustesse** et la
     **pérennité** du code
