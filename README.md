# Forge Windows 11 — v0.4.0 FR Preview

[**Télécharger la version française (Releases)**](https://github.com/philippe015/Forge-Windows-11/releases)

## Nouveau : Assistant FR (v0.4.0)
1. Fermez Forge. Lancez le gestionnaire, sélectionnez le dossier parent de Forge, cliquez sur **Installer / actualiser Assistant FR** (installe uniquement SentencePiece si nécessaire), puis relancez Forge.
2. Ouvrez l'onglet **Assistant FR**. Téléchargez le traducteur OPUS-MT (Apache 2.0, environ 301 Mo) une fois. Les traductions ultérieures sont locales, sur CPU.
3. Saisissez vos descriptions positives et négatives, traduisez et vérifiez le texte anglais, choisissez un style et profil GPU, préparez les réglages puis envoyez-les vers Texte vers image. Cliquez sur Générer dans Forge. Les profils sont des suggestions, pas des garanties de VRAM ; choisissez le checkpoint approprié. Mode expert : taille, étapes, CFG, graine.
4. Pour l'agrandissement, importez une image et choisissez un agrandisseur IA disponible. Premier téléchargement éventuel par Forge. Résolution dans une enveloppe UHD (3840 × 2160 en paysage, inversée en portrait), sans recadrage. Ce n'est pas une génération native 4K. Réduisez la taille source ou le facteur en cas de mémoire insuffisante.
5. Le gestionnaire ajoute SDXL Refiner (licence OpenRAIL++), à utiliser en complément de SDXL Base, et un bouton ouvrant la page des versions GitHub. Pas de mise à jour silencieuse automatique.

Tests CI : logique des profils, dimensions UHD, syntaxe Python et installation du gestionnaire. Traduction réelle, intégration de l'onglet Forge, génération et agrandissement GPU à valider sur Windows. Le moteur Forge officiel reste inchangé ; l'assistant est une extension locale facultative.

## Interface Forge en français
Le gestionnaire active la traduction native lors de l'installation. Pour une installation existante, fermez Forge, sélectionnez le dossier parent, cliquez sur **Activer le français**, puis relancez Forge. Le bouton **Revenir à l'anglais** désactive la traduction. Le fichier config.json est conservé, avec sauvegarde avant la première modification. Le dictionnaire embarqué provient de [Language Diffusion](https://github.com/xXIlRizzoXx/sd-webui-language-diffusion), licence MIT incluse, et comporte 2857 entrées, avec adaptation du vocabulaire de génération. Les termes spécifiques aux extensions et aux modèles peuvent rester en anglais. Le nouvel assistant peut traduire les descriptions localement.


Installateur communautaire indépendant pour [Stable Diffusion WebUI Forge](https://github.com/lllyasviel/stable-diffusion-webui-forge) de lllyasviel (AGPL-3.0). Le moteur et les modèles sont téléchargés depuis leurs sources officielles, sans redistribution.

## Installation FR
Windows 11 x64, NVIDIA, pilote récent, 16 Go de RAM et 50 Go libres conseillés. Télécharger les sources, extraire le ZIP puis lancer Installer.cmd. Choisir le dossier parent de Forge. Installer Forge, télécharger SDXL ou SD 1.5 après lecture de la licence, puis lancer Forge. Interface locale : http://127.0.0.1:7860. Internet requis pour l'installation, les modèles et les mises à jour. Une fois les dépendances présentes, la génération peut fonctionner hors ligne.

Le gestionnaire permet de réutiliser une installation existante, d'afficher le GPU, de lancer une mise à jour facultative et de sauvegarder un dossier incomplet avant réparation. Les modèles sont contrôlés par SHA256 ; les fichiers existants différents ne sont pas écrasés. L'archive officielle Forge n'a pas de SHA256 épinglé. Fermer Forge avant maintenance. Les données sont conservées lors de la désinstallation du gestionnaire.

## GPU
- 6 Go : SD 1.5, 512 x 512, batch 1.
- 8 Go : SDXL, 1024 x 1024, batch 1 ; réduire la résolution si nécessaire.
- 12–24 Go : SDXL ; ajuster progressivement.
Forge gère sa mémoire automatiquement. Conseils non benchmarkés.

## Compilation
Installer Inno Setup 6 puis exécuter dans PowerShell : `powershell -NoProfile -ExecutionPolicy Bypass -File .\build-windows.ps1`.
Résultat attendu : dist/Forge-Windows-11-Setup.exe (non signé). La v0.4.0 FR nécessite encore une validation Windows et GPU réelle. La v0.1.0 a été testée avec succès par le propriétaire du dépôt.

## EN — Quick start
Extract the source ZIP, run Installer.cmd, choose the parent data folder, install Forge, download a model after reviewing its license, then launch Forge. Internet is needed for installation and updates. Existing models and images are retained. The optional Inno Setup build creates an unsigned installer. GPU generation has not yet been validated for this preview.

## Credits
Upstream Forge: https://github.com/lllyasviel/stable-diffusion-webui-forge
SDXL: https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0
SD 1.5: https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5
Each upstream component and model retains its own license.
