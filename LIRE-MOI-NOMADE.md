# Forge Windows 11 — édition Nomade FR v0.9.0

1. Extraire **tout** le ZIP dans un dossier du support externe (ex. E:\Forge-Nomade). Ne pas lancer depuis le ZIP.
2. Double-cliquer sur Lancer-Forge-Nomade.cmd. L'édition nomade utilise ce dossier et ne crée pas d'installation classique.
3. Première préparation avec Internet : Installer Forge, installer un modèle après lecture de sa licence, puis Lancer Forge. Terminer les éventuels téléchargements des dépendances, tester une image et les outils souhaités. L'Assistant FR et certains agrandisseurs/restaurateurs nécessitent des téléchargements supplémentaires.
4. Fermer la console Forge puis le gestionnaire et éjecter le support proprement.
5. Sur un autre PC Windows 11 x64 avec pilote NVIDIA/CUDA compatible, brancher le support puis relancer le même fichier CMD. La lettre du disque est calculée à chaque ouverture. Après préparation, cocher Démarrage hors ligne et lancer Forge. Ce mode saute la préparation et interdit les téléchargements Hugging Face/pip ; ce n'est pas un pare-feu. Certaines extensions peuvent encore demander Internet.

Le ZIP ne contient pas les poids IA ni le moteur multi-Go. Il contient le gestionnaire, les extensions FR et le lanceur. Le moteur officiel est téléchargé sur le support à la première installation.

Stockage : SSD USB 3.x, NTFS conseillé, exFAT possible, FAT32 refusé. 128 Go minimum conseillé, 256 Go plus confortable. 16 Go de RAM et 8 Go de VRAM conseillés. Aucun formatage automatique.

Les modèles, images, paramètres et presets sont stockés dans Forge/webui, les caches principaux dans cache. Le lanceur utilise le Python embarqué, sans venv externe, et les chemins sont reconstruits à chaque exécution. Windows, le navigateur, les pilotes et certaines extensions peuvent conserver des traces ou des caches ailleurs. Les extensions tierces et chemins absolus personnalisés ne sont pas automatiquement migrés. Conserver les réglages de dossier par défaut/relatifs. Aucun accès administrateur requis pour le gestionnaire ; le PC doit déjà avoir ses pilotes et éventuels runtimes système.

Pour réutiliser une installation classique : fermez Forge puis copiez son dossier Forge complet dans le dossier Nomade vide (sans écraser une installation existante). Les caches d'extensions propres au PC devront éventuellement être téléchargés de nouveau. Si le Python officiel system/python est absent, une préparation du moteur officiel nomade est nécessaire.

Les deux éditions sont distinctes. Tests CI : contenu ZIP, détection des dossiers, environnement portable après déplacement et syntaxe. Une vraie génération sur deux machines avec changement de lettre USB reste à valider.
