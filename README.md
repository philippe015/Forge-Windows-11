# Forge Windows 11 — v0.14.0 FR Cyberpunk

**Édition classique Windows 11 non portable — by Philou Cyberpunk**

| Accès rapide | Lien |
|---|---|
| **Télécharger v0.14.0 FR** | [Forge-Windows-11-Setup.exe](https://github.com/philippe015/Forge-Windows-11/releases/download/v0.14.0/Forge-Windows-11-Setup.exe) |
| **Manuel utilisateur complet (17 chapitres)** | [Notice v0.14.0 FR — Cyberpunk Intelligence+](docs/NOTICE-UTILISATEUR-v0.14.0-FR.md) |
| Vérifier le fichier | [SHA256SUMS.txt](https://github.com/philippe015/Forge-Windows-11/releases/download/v0.14.0/SHA256SUMS.txt) |
| État de compilation | [CI Windows réussie](https://github.com/philippe015/Forge-Windows-11/actions/runs/47126513040) |
| Versions et assistance | [Releases](https://github.com/philippe015/Forge-Windows-11/releases) · [Issues](https://github.com/philippe015/Forge-Windows-11/issues) |

> **Démarrage rapide :** installer le Setup, sélectionner le dossier parent de Forge, installer le moteur, installer et activer SDXL Base 1.0 après lecture de sa licence, puis lancer Forge. Les fonctions avancées sont expliquées dans le manuel. Préversion : génération GPU et intégration réelle des nouveaux onglets à valider.

[Ancienne notice v0.10.0 (archive)](docs/NOTICE-UTILISATEUR-v0.10.0-FR.md)

## v0.14.0 — Cyberpunk Intelligence+
- Nouvel onglet **Intelligence+** : cockpit local (checkpoint actif, GPU, VRAM libre, PyTorch/CUDA), assistant de composition à règles photographiques (sujet, cadrage, ambiance, éclairage, scène, qualité, format, graine), et transfert natif des réglages vers Texte vers image. Pas de LLM ni de service cloud ajouté. La traduction locale facultative reste dans Assistant FR.
- Galerie en lecture seule : miniatures des fichiers déjà générés dans les dossiers de sortie configurés de Forge, filtre par nom, 20/50/100 résultats et reprise des paramètres intégrés aux images. Pas de journal supplémentaire, de suppression ni de modification des originaux. Parcours limité à 20 000 fichiers, 100 Mio/fichier et 40 MP/image, liens/jonctions ignorés. Les images sans métadonnées ne permettent pas de reprendre les réglages. L'interface Forge doit rester privée si les images sont privées.
- Gestionnaire Windows : identité Intelligence+, accès direct à la notice et aux nouveautés GitHub ; les outils GPU, Studio Photo, LoRA et ControlNet existants sont conservés.
- Fermer Forge, installer la version classique puis le relancer depuis le gestionnaire. CI : tests de composition, sérialisation, inventaire borné et confinement des chemins, syntaxe et installateur. Le comportement réel de l'interface et les générations CUDA restent à tester.

## v0.13.0 — Creative Studio PRO
- Nouvel onglet **Creative Studio PRO** : bibliothèque locale LoRA et ControlNet, import de safetensors de confiance (contrôle structurel, sans écrasement), inventaire et préparation du tag LoRA à copier dans le prompt. Actualisez les menus natifs après import. Aucun téléchargement automatique de modèles tiers ; vérifier licence, provenance et compatibilité.
- Assistant ControlNet natif : contours Canny, profondeur, pose et lignes, propositions de poids et intervalle, candidats locaux par nom. Il ne configure pas automatiquement les unités ; suivez le guide dans ControlNet Integrated. Choisir le modèle adapté à SDXL ou SD 1.5. Aucun second moteur ControlNet.
- Agrandissement IA par tuiles (128, 256, 384, 512 px), marge de contexte et recadrage, choix du modèle natif, suivi de progression, 4K/8K en conservant les proportions. Assemblage RGB plafonné à 40 MP ; une réduction initiale ou un ajustement Lanczos final peuvent être nécessaires. Les raccords et la consommation GPU dépendent du modèle. 8K n'est pas une génération native garantie.
- Installer le gestionnaire classique puis relancer Forge après avoir fermé son ancienne instance. Tests CI : inventaire, import sans écrasement, structure safetensors, géométrie des tuiles, syntaxe et installateur. Le fonctionnement dans Forge et les performances GPU doivent être testés sur Windows.

## v0.12.0 — Photo Intelligence
- Profils photo par modèle reconnu automatiquement : SDXL Base 1.0 officiel, RealVisXL, Juggernaut XL et Realistic Vision. CFG et étapes spécifiques, avec conservation du budget de pixels, du sujet, des presets personnels et de la sélection du checkpoint. Ce sont des réglages proposés, pas des performances ou une qualité certifiées.
- Nouvel onglet **Photo Intelligence** : importer une photo (12 MP max), choisir Visage/Main, prévisualiser une zone détectée ou définir un rectangle en pourcentages, puis lancer la retouche locale Inpaint avec le checkpoint actif. Une seule zone par passage. Masque validé, pixels hors masque conservés par composition, original non écrasé. Réglage de débruitage 0,15–0,60 (défaut 0,35).
- Visages : détection frontale OpenCV si la cascade est présente. Mains : MediaPipe seulement si son API historique est déjà disponible dans Forge ; aucune dépendance nouvelle installée automatiquement. Sélection manuelle toujours disponible. La détection et la correction peuvent échouer ; vérifier le résultat, notamment identité et doigts.
- Fermer Forge, installer la version classique, puis lancer Forge via le gestionnaire pour mettre à jour l'extension. La v0.11.0 corrigée est disponible ; les tests CI de la v0.12.0 vérifient la géométrie, les profils, la syntaxe et l'installateur, pas la génération réelle ni les détecteurs sur GPU.

## v0.11.0 — Performance & Stability
- Gestionnaire : **Diagnostic GPU / RAM / VRAM** (NVIDIA, pilote, charge, température, mémoire globale, RAM, disque libre), actualisation périodique et copie du rapport. Les valeurs indisponibles ne sont pas inventées.
- Modèles : les fichiers .download.part sont conservés après une interruption ; relancer le même bouton pour tenter la reprise HTTP. SHA-256 obligatoire avant installation. Fichier invalide mis à part sans écraser un checkpoint existant. Si le serveur refuse la reprise, l'ancien fichier est conservé et une nouvelle tentative est nécessaire. Le moteur Forge (archive non épinglée) ne reprend pas les téléchargements partiels.
- Onglet **Performance FR** : benchmark réel sur le modèle actif SDXL/SD 1.5, 1 ou 3 générations fixes, profil Rapide ou Équilibré, rapport JSON local (temps médian, GPU, CUDA, VRAM libre initiale, dimensions, étapes). Premier passage peut inclure le chargement du modèle. La famille est choisie par l'utilisateur ; aucune modification automatique du checkpoint, de la précision ou du profil GPU.
- Garde-fou mémoire avant benchmark et message d'erreur OOM ; pas de garantie que la VRAM libre suffise, ni de relance automatique.
- Fermer Forge, installer le gestionnaire classique puis relancer pour installer l'extension. Tests CI sans GPU : parsing, logique de benchmark, calcul de reprise, vérification de hash, installateur. Reprise réseau réelle et génération CUDA à tester sur Windows. Les anciens modèles et presets restent en place.

## v0.10.1 — SDXL Base officiel (Stability AI)
Le modèle de référence est [Stable Diffusion XL Base 1.0](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0). Cliquez sur **SDXL 1.0 OFFICIEL — installer et activer**, lisez et acceptez sa licence CreativeML Open RAIL++-M. Fermez Forge avant l'opération. Le gestionnaire télécharge le checkpoint safetensors officiel (6,94 Go), contrôle son SHA-256 publié sur la [fiche du fichier](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/blob/main/sd_xl_base_1.0.safetensors), ou vérifie le fichier déjà présent sans le retélécharger. Puis il sélectionne ce modèle dans config.json pour le prochain lancement, avec sauvegarde config.json.before-forge-sdxl. Aucun autre réglage n'est modifié. Les autres modèles restent disponibles. Le Refiner est facultatif. Forge utilise son propre moteur local : inutile d'installer un second pipeline Diffusers. Les presets restent compatibles avec SDXL Base. Tests CI : configuration et sauvegarde ; téléchargement réel et génération GPU à vérifier.

## Édition classique Cyberpunk v0.10.0 — by Philou Cyberpunk
Le gestionnaire classique dispose d'un tableau de bord sombre en quatre zones (moteur, modèles, création, interface), accents cyan et magenta, iconographie originale et signature. L'installateur Windows utilise le mode sombre Inno Setup (6.6 minimum) et des visuels de marque générés lors du build. La signature est une attribution graphique, pas une signature numérique de l'exécutable.
Dans Forge, un thème CSS local est installé par défaut au lancement depuis le gestionnaire classique. Boutons Thème Cyberpunk Forge et Thème Forge standard : fermer Forge, appliquer, relancer. Seul le fichier de l'extension philou-cyberpunk-theme est modifié ; user.css et le moteur restent intacts. Les photos ne sont pas filtrées. Les modèles, images, presets et outils existants sont conservés. Le rendu CSS dépend de la version de Forge/Gradio et doit être testé en conditions réelles.
L'édition nomade reste disponible dans la release v0.9.0 et n'est plus reconstruite pour les versions classiques.

## Édition Nomade USB v0.9.0
Téléchargez **Forge-Windows-11-Nomade.zip**, extrayez-le sur un SSD ou une clé USB NTFS/exFAT, puis ouvrez Lancer-Forge-Nomade.cmd. Première installation avec Internet ; le ZIP ne contient pas le moteur ni les modèles. Le dossier du support est automatiquement utilisé, avec Python embarqué et caches principaux locaux. Le mode hors ligne demande une préparation complète. Windows 11 x64 et NVIDIA/CUDA compatibles requis. Consultez [LIRE-MOI-NOMADE.md](LIRE-MOI-NOMADE.md) pour les limites, les instructions de migration et le test sur un autre PC. Le Setup.exe classique reste disponible.

## Correctif v0.8.1 — installation des modèles
Le gestionnaire vérifie la présence de Forge avant l'acceptation de la licence des modèles. Si Forge est absent, installez le moteur ou sélectionnez le dossier parent de l'installation existante. Les erreurs du backend sont affichées avec leur cause. Aucun modèle ni preset existant n'est supprimé. Le self-test vérifie la détection des dossiers complets et incomplets.

## Nouveautés v0.8.0 — Presets photo avancés
Version v0.7.0 : compilation réussie et fonctionnement confirmé par l'utilisateur.
Dans Texte vers image > Presets photo réaliste :
- 27 presets, dont 16 nouveaux : reportage, portrait naturel, portrait en pied, mode, forêt, mer, montagne, hiver, coucher de soleil, ciel étoilé, sport, produit, gastronomie, bijoux, immobilier et fêtes.
- 3 niveaux de qualité : Rapide, Équilibré (défaut), Détails. 7 formats (dont format du preset). Résolution adaptée au budget de pixels et au modèle connu ; en SDXL VRAM limitée : environ 0,59 / 0,79 / 1,05 MP maximum. Les budgets sont indicatifs et non une garantie de mémoire disponible. Le mode Détails peut être lent sur 8 Go.
- Prévisualiser les réglages avant application. Annuler le dernier preset restaure les champs précédents de la session, y compris le prompt (les modifications faites depuis l'application peuvent être perdues).
- Option Enrichir les prompts : désactiver pour conserver exactement le texte existant. Les anciens suffixes connus sont remplacés, sans supprimer le sujet ni les indications Studio photo adjacentes. Textures, peau et éclairages plus naturels ; débruitage réduit à 0,20 pour portraits et macro.
- Haute résolution facultative, désactivée par défaut ; utiliser Studio FR pour agrandir séparément sur VRAM limitée. Les presets personnels existants restent compatibles.
Les tests couvrent les 27 × 3 familles × 3 qualités × 7 formats, les dimensions, la conservation des descriptions et la compatibilité des anciens presets. L'intégration réelle et la qualité des générations restent à tester sur GPU.

## Nouveautés v0.7.0 — Studio photo FR
Version v0.6.0 : fonctionnement confirmé par le test utilisateur.
- Dans Texte vers image > Presets photo réaliste > **Studio photo — objectif et lumière**, sélectionnez objectif (24–200 mm), ouverture (f/1.4 à f/11), éclairage et détails (peau/yeux, mains, textures). Appliquez les réglages : ils enrichissent le prompt sans modifier le modèle actif. Ce sont des indications textuelles, pas une simulation optique exacte.
- Onglet **Studio photo FR** : importer une image, lire ses paramètres Forge s'ils sont présents, les réutiliser avec la fonction native de collage (vérifiez le modèle et les réglages proposés). Envoyer la photo vers Image vers image ou Inpaint pour une correction masquée des mains, yeux ou visage. Pas de détection/correction automatique des mains.
- Restauration facultative des visages avec CodeFormer/GFPGAN si disponibles ; mélange faible par défaut (25 %). Peut changer les détails du visage. Comparez l'original.
- Agrandissement 4K/8K : enveloppes 3840×2160 et 7680×4320, inversées en portrait, proportions conservées. Un passage IA natif, puis interpolation Lanczos si nécessaire, explicitement signalée. Limite source 36 MP, intermédiaire 40 MP ; restauration visage 12 MP. Pas de génération native 8K. 8K exige beaucoup de RAM ; sur 8 Go de VRAM, commencer en 4K avec un agrandisseur tuilé (réglages Forge).
- Fermer Forge, installer le nouveau gestionnaire, lancer Forge ou cliquer sur Installer / actualiser les presets et Studio FR. Les presets personnels et modèles restent en place.
Tests CI : assemblage des prompts, dimensions et garde-fous, syntaxe, installateur. Intégration réelle, retouche et VRAM non benchmarkées.

## Nouveautés v0.6.0
Version précédente v0.5.0 : fonctionnement des presets confirmé par le test utilisateur.
- Gestionnaire > **Modèles photoréalistes** : RealVisXL V5.0 FP16 (6,94 Go), Juggernaut XL v9 (7,11 Go), Realistic Vision V6 FP16 (2,13 Go + VAE 335 Mo). Fichiers officiels Hugging Face, empreintes SHA256 issues de leurs pages de fichiers. Lecture et acceptation des licences requises. Redémarrer Forge ou actualiser la liste puis sélectionner le checkpoint. Pour Realistic Vision, conserver le VAE automatique ou sélectionner le VAE associé.
- Dans les presets, **Automatique** détecte la famille des modèles connus par leur nom et la VRAM CUDA. Pour les modèles inconnus, sélectionner la famille manuellement ; Flux, SD3, Lightning, Turbo et Refiner ont des réglages distincts. Haute résolution refusée en mode automatique VRAM limitée ; utiliser agrandissement séparé. Il ne s'agit pas d'un benchmark ni d'une modification des allocations mémoire de Forge.
- 11 presets : ajout de Macro, Animaux, Architecture, Automobile, Studio professionnel. Les prompts restent modifiables. Réglages Juggernaut adaptés à sa fiche : DPM++ 2M Karras, CFG 5, 30 étapes minimum.
- **Mes presets personnalisés** : enregistrer les réglages sous un nom unique et les recharger. Fichier JSON local dans l'extension, aucune description ni image enregistrée. Maximum 100 presets, pas d'écrasement silencieux.
Tests automatisés : logique des presets, détection par nom, sauvegarde et lecture JSON, syntaxe et installateur. Téléchargements multi-Go, qualité GPU et intégration réelle de la nouvelle UI restent à tester.

## Presets photo réaliste (v0.5.0)
Dans **Texte vers image**, section génération (près des scripts), ouvrez **Presets photo réaliste**, choisissez Général, Portrait, Paysage, Nuit / Ville, Intérieur ou Noël / Illuminations. Sélectionnez la famille correspondant au checkpoint (SDXL, SDXL - VRAM limitée, SD 1.5), puis cliquez sur **Appliquer le preset photo**. Les réglages et les suffixes photo sont appliqués aux champs existants, sans effacer le sujet ni le prompt négatif personnel. Les suffixes ajoutés par les presets sont remplaçables et ne s'accumulent pas. Haute résolution 1,5× facultative, débruitage 0,25 et 12 étapes ; désactivée par défaut. Le checkpoint et la graine ne sont pas modifiés. Pour le photoréalisme, utiliser RealVisXL, Juggernaut XL ou Realistic Vision selon la famille. Les presets sont indicatifs, non benchmarkés.
L'installation ou le lancement depuis le nouveau gestionnaire installe automatiquement l'extension sans dépendance ni téléchargement supplémentaire. Fermez Forge avant la première activation. Bouton manuel **Installer / actualiser les presets photo** disponible.
CI vérifie la logique des presets et leur syntaxe ; l'affichage, l'application des champs natifs et la génération restent à tester sur Forge réel.

## Correctif v0.4.1 — démarrage photoréaliste
L'activation FR ne dépend plus de Python : si Forge est absent, la langue est mémorisée puis appliquée à l'installation. Les fichiers JSON sont écrits en UTF-8 sans BOM, avec sauvegarde. Une erreur de langue ne bloque plus une installation du moteur réussie. Sur une nouvelle installation, le profil photo est ajouté si ui-config.json n'existe pas. Pour une installation existante, fermez Forge et cliquez sur **Appliquer le profil photoréaliste au démarrage** ; cette action modifie les valeurs photo seulement et conserve une sauvegarde ui-config.json.before-forge-photo. Les autres paramètres restent intacts.
Profil indicatif : 512 px / 22 étapes sous 7 Go ; 768 px / 28 étapes pour 7–10 Go ; 1024 px / 28 étapes à partir de 11 Go. CFG 6, DPM++ 2M, Karras, batch 1, haute résolution désactivée, prompts photo positifs et négatifs. Sélectionnez un checkpoint SDXL Base ou SD 1.5 selon le matériel. Le profil ne télécharge pas de modèle et ne garantit pas le photoréalisme. L'assistant FR démarre également sur le style Photoréalisme.
Tests utilisateur v0.4.0 : démarrage Forge réussi, erreur d'activation FR au début de l'installation signalée ; message exact non fourni. Correctif à valider en conditions réelles.

## Assistant FR (v0.4.1)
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
Windows 11 x64, NVIDIA, pilote récent, 16 Go de RAM et 50 Go libres conseillés. Télécharger et exécuter le Setup.exe de la v0.14.0 (lien en haut de page). Consulter la notice complète. L'installation depuis les sources avec Installer.cmd est une méthode alternative. Choisir le dossier parent de Forge. Installer Forge, télécharger SDXL ou SD 1.5 après lecture de la licence, puis lancer Forge. Interface locale : http://127.0.0.1:7860. Internet requis pour l'installation, les modèles et les mises à jour. Une fois les dépendances présentes, la génération peut fonctionner hors ligne.

Le gestionnaire permet de réutiliser une installation existante, d'afficher le GPU, de lancer une mise à jour facultative et de sauvegarder un dossier incomplet avant réparation. Les modèles sont contrôlés par SHA256 ; les fichiers existants différents ne sont pas écrasés. L'archive officielle Forge n'a pas de SHA256 épinglé. Fermer Forge avant maintenance. Les données sont conservées lors de la désinstallation du gestionnaire.

## GPU
- 6 Go : SD 1.5, 512 x 512, batch 1.
- 8 Go : SDXL, 1024 x 1024, batch 1 ; réduire la résolution si nécessaire.
- 12–24 Go : SDXL ; ajuster progressivement.
Forge gère sa mémoire automatiquement. Conseils non benchmarkés.

## Compilation
Installer Inno Setup 6 puis exécuter dans PowerShell : `powershell -NoProfile -ExecutionPolicy Bypass -File .\build-windows.ps1`.
Résultat attendu : dist/Forge-Windows-11-Setup.exe (non signé). La compilation de la v0.14.0 FR est validée ; les générations GPU et les interfaces réelles restent à tester. La v0.1.0 a été testée avec succès par le propriétaire du dépôt.

## EN — Quick start
Extract the source ZIP, run Installer.cmd, choose the parent data folder, install Forge, download a model after reviewing its license, then launch Forge. Internet is needed for installation and updates. Existing models and images are retained. The optional Inno Setup build creates an unsigned installer. GPU generation has not yet been validated for this preview.

## Credits
Upstream Forge: https://github.com/lllyasviel/stable-diffusion-webui-forge
SDXL: https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0
SD 1.5: https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5
Each upstream component and model retains its own license.
