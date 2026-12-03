# FORGE // CYBERPUNK INTELLIGENCE+

**Manuel utilisateur complet — v0.14.0 FR — by Philou Cyberpunk**

Édition communautaire Windows 11 x64, classique (non portable) · 3 décembre 2026

[**Télécharger Forge Windows 11 Setup.exe v0.14.0**](https://github.com/philippe015/Forge-Windows-11/releases/download/v0.14.0/Forge-Windows-11-Setup.exe) · [Publication et SHA256](https://github.com/philippe015/Forge-Windows-11/releases/tag/v0.14.0) · [Signaler un problème](https://github.com/philippe015/Forge-Windows-11/issues)

> Cette édition communautaire facilite l'installation et l'utilisation de [Stable Diffusion WebUI Forge](https://github.com/lllyasviel/stable-diffusion-webui-forge) de lllyasviel. Le moteur, les modèles IA et les extensions natives conservent leurs licences respectives. La v0.14.0 est une préversion dont la compilation Windows et les tests automatisés sont réussis ([résultat CI](https://github.com/philippe015/Forge-Windows-11/actions/runs/47126513040)). Cela ne certifie pas encore toutes les opérations de génération, les téléchargements multi-Go ou les interfaces sur un GPU réel.

## Sommaire

1. [Configuration et installation](#1-configuration-et-installation)
2. [Gestionnaire Windows](#2-gestionnaire-windows)
3. [Modèles IA](#3-modèles-ia)
4. [Première image](#4-première-image)
5. [Comprendre les réglages](#5-comprendre-les-réglages)
6. [Presets photographiques](#6-presets-photographiques)
7. [Assistant FR et Intelligence+](#7-assistant-fr-et-intelligence)
8. [Studio Photo et Photo Intelligence](#8-studio-photo-et-photo-intelligence)
9. [Creative Studio PRO et LoRA](#9-creative-studio-pro-et-lora)
10. [ControlNet](#10-controlnet)
11. [Agrandissement 4K et 8K](#11-agrandissement-4k-et-8k)
12. [Galerie et historique](#12-galerie-et-historique)
13. [Performance et diagnostic](#13-performance-et-diagnostic)
14. [Exemples pratiques](#14-exemples-pratiques)
15. [Dépannage](#15-dépannage)
16. [Sauvegarde et mises à jour](#16-sauvegarde-et-mises-à-jour)
17. [Confidentialité et validation](#17-confidentialité-et-validation)

## 1. Configuration et installation

| Composant | Configuration conseillée |
|---|---|
| Système | Windows 11 x64 ; édition classique installée sur disque |
| Carte graphique | NVIDIA avec pilote CUDA compatible |
| VRAM | 6 Go : SD 1.5 ; 8 Go : SDXL en profil limité ; 12 Go et plus : SDXL avec davantage de marge |
| RAM | 16 Go conseillés ; 32 Go peuvent être utiles pour les grandes images |
| Disque | SSD, au moins 50 Go libres conseillés, davantage pour plusieurs checkpoints |
| Réseau | Internet pour installer le moteur, télécharger les poids et mettre à jour |

Ces configurations sont des points de départ, pas des garanties de compatibilité ou de temps de génération. Le contrôle initial d'espace disque pour le moteur exige 25 Gio ; les modèles nécessitent un espace supplémentaire.

### Installation pas à pas

1. Télécharger [Forge-Windows-11-Setup.exe](https://github.com/philippe015/Forge-Windows-11/releases/download/v0.14.0/Forge-Windows-11-Setup.exe). Ne pas prendre l'ancien ZIP nomade.
2. Télécharger aussi [SHA256SUMS.txt](https://github.com/philippe015/Forge-Windows-11/releases/download/v0.14.0/SHA256SUMS.txt). Vérifier que l'empreinte du Setup téléchargé correspond exactement à celle publiée. L'installateur communautaire n'est pas signé numériquement.
3. Exécuter le Setup, choisir le dossier d'installation et éventuellement créer le raccourci Bureau. Pour une mise à niveau, garder le même dossier.
4. Dans le gestionnaire, sélectionner le **dossier parent de Forge**. Exemple : D:\Forge-Windows-11, et non D:\Forge-Windows-11\Forge.
5. Cliquer sur **Installer Forge** si le moteur n'est pas déjà présent. Le gestionnaire récupère le paquet officiel, l'extrait et lance sa préparation. Le Setup seul ne contient ni le moteur complet ni les poids IA.
6. Cliquer sur **SDXL 1.0 OFFICIEL — installer et activer**, ouvrir la fiche du modèle, lire la licence et l'accepter si elle convient.
7. Cliquer sur **Lancer Forge**. Le premier lancement peut installer des dépendances. Ouvrir l'adresse locale indiquée dans la console, généralement http://127.0.0.1:7860. Conserver la console du moteur ouverte pendant l'utilisation.

Vérification de l'installateur avec PowerShell, depuis le dossier contenant le Setup :

~~~powershell
Get-FileHash -LiteralPath '.\Forge-Windows-11-Setup.exe' -Algorithm SHA256
Get-Content -LiteralPath '.\SHA256SUMS.txt'
~~~

Comparer les 64 caractères hexadécimaux. Si les empreintes diffèrent, ne pas exécuter le fichier. Le contrôle SHA-256 vérifie la correspondance avec le fichier publié, mais ne remplace pas une signature numérique.

### Réutiliser une installation existante

Choisir le dossier parent qui contient les fichiers suivants :

~~~
D:\Forge-Windows-11\
  Forge\
    run.bat
    update.bat
    webui\
      launch.py
      models\
      outputs\
~~~

Le gestionnaire doit afficher « Installation Forge détectée ». Fermer l'ancienne instance de Forge avant toute maintenance. Le dossier choisi dans le gestionnaire peut être distinct du dossier du Setup ; noter ce chemin et le sélectionner de nouveau si nécessaire.

## 2. Gestionnaire Windows

Le tableau de bord Cyberpunk est organisé en quatre zones.

| Zone | Bouton | Fonction |
|---|---|---|
| Moteur | Installer Forge | Préparer le moteur officiel, conserver une installation complète existante |
| Moteur | Mettre à jour | Lancer update.bat et actualiser les extensions communautaires |
| Moteur | Réparer | Mettre à jour une installation valide ou conserver le dossier incomplet avant réinstallation |
| Modèles IA | SDXL 1.0 OFFICIEL | Télécharger ou vérifier le checkpoint et le sélectionner au prochain lancement |
| Modèles IA | Autres modèles photo | RealVisXL, Juggernaut XL, Realistic Vision |
| Modèles IA | SD 1.5 / SDXL Refiner | Installer un autre checkpoint après acceptation de la licence |
| Création | Lancer Forge | Actualiser les extensions locales et ouvrir Forge |
| Création | Installer / actualiser les presets et Studio FR | Copier ou mettre à jour les outils communautaires, dont Performance FR, Photo Intelligence, Creative Studio PRO et Intelligence+ |
| Création | Installer / actualiser Assistant FR | Installer séparément l'assistant de traduction et SentencePiece si nécessaire |
| Création | Appliquer le profil photoréaliste au démarrage | Modifier explicitement certaines valeurs par défaut de création, avec sauvegarde |
| Création | Diagnostic GPU / RAM / VRAM | Afficher les mesures locales du matériel |
| Interface | Activer le français / Revenir à l'anglais | Modifier la localisation native |
| Interface | Thème Cyberpunk Forge / Thème Forge standard | Installer ou retirer le thème communautaire |
| Interface | Ouvrir mes images | Ouvrir le dossier Forge/webui/outputs standard |
| Interface | Journal | Lire maintenance.log |
| Interface | Vérifier les versions GitHub | Consulter les publications |
| Interface | Notice et nouveautés GitHub | Ouvrir la documentation du dépôt |

La case de mise à jour avant lancement est facultative. Pour un environnement de création stable, éviter de mettre le moteur à jour avant chaque session. Fermer Forge et sa console avant d'appliquer les changements de langue, thème, presets ou modèles. Une fois les changements terminés, relancer depuis le gestionnaire.

## 3. Modèles IA

Un checkpoint est le fichier de poids du modèle qui génère les images. Il ne faut pas confondre le checkpoint avec un preset, qui règle simplement les paramètres.

| Modèle | Famille | Taille indicative affichée | Usage proposé |
|---|---|---:|---|
| [SDXL Base 1.0 officiel](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) | SDXL | 6,94 Go | Modèle de référence polyvalent |
| [RealVisXL V5.0 FP16](https://huggingface.co/SG161222/RealVisXL_V5.0) | SDXL | 6,94 Go | Portraits et scènes photoréalistes |
| [Juggernaut XL v9](https://huggingface.co/RunDiffusion/Juggernaut-XL-v9) | SDXL | 7,11 Go | Photo éditoriale et scènes détaillées |
| [Realistic Vision V6 + VAE](https://huggingface.co/SG161222/Realistic_Vision_V6.0_B1_noVAE) | SD 1.5 | 2,47 Go environ | Alternative plus légère |
| [Stable Diffusion 1.5](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5) | SD 1.5 | 4,27 Go | Modèle de base léger en VRAM |
| [SDXL Refiner](https://huggingface.co/stabilityai/stable-diffusion-xl-refiner-1.0) | Complément SDXL | 6,08 Go | Étape facultative de finition, pas le premier checkpoint à choisir |

Les tailles sont les indications du gestionnaire, non des mesures effectuées pendant cette publication. Lire la licence de chaque modèle ; SDXL Base utilise CreativeML Open RAIL++-M.

Le bouton SDXL télécharge exactement sd_xl_base_1.0.safetensors, le compare à l'empreinte de référence codée dans Backend.ps1, puis enregistre son nom dans config.json. La sélection des autres checkpoints se fait dans la liste native de Forge après actualisation ou redémarrage. Vérifier la configuration VAE de Realistic Vision ; le VAE associé est téléchargé avec ce modèle, mais il faut contrôler qu'il est effectivement reconnu et sélectionné dans Forge.

Le Refiner est facultatif. Ne pas le traiter comme un SDXL Base dans les presets. LoRA et ControlNet doivent également correspondre à la famille du checkpoint. Les modèles Turbo, Lightning, LCM, FLUX ou SD3 nécessitent des réglages propres ; les presets standards ne sont pas conçus pour eux.

### Reprise des téléchargements

En cas de coupure, relancer le même bouton de modèle. Le gestionnaire tente de reprendre le fichier .download.part si le serveur accepte les requêtes de plage. Les téléchargements achevés sont contrôlés par SHA-256 avant promotion en checkpoint. Les fichiers d'empreinte incorrecte sont mis à l'écart ; un checkpoint existant différent n'est pas écrasé. Ne jamais contourner le contrôle d'intégrité. En cas d'échec répété, consulter le journal et signaler la référence du modèle. La reprise ne s'applique pas au paquet moteur Forge non épinglé.

## 4. Première image

1. Ouvrir **Texte vers image** (txt2img).
2. Sélectionner SDXL Base 1.0 dans la liste des checkpoints.
3. Dans le prompt positif, saisir le sujet et l'environnement. Pour les modèles cités, l'anglais est un bon point de départ.
4. Dans le prompt négatif, préciser les défauts à éviter, par exemple cartoon, illustration, CGI, plastic texture, blurry, watermark.
5. Ouvrir **Presets photo réaliste**, choisir Général, Automatique, Équilibré et un format adapté.
6. Prévisualiser les réglages, appliquer le preset puis cliquer sur Générer. Pour un GPU de 8 Go, désactiver la haute résolution et garder une image à la fois.
7. Examiner l'image, modifier un élément à la fois et générer de nouveau. Conserver la graine si l'on souhaite comparer les réglages.

Le résultat est enregistré selon les options natives de Forge. Le dossier standard est Forge/webui/outputs ; une configuration personnalisée peut utiliser d'autres dossiers.

## 5. Comprendre les réglages

| Réglage | Explication |
|---|---|
| Prompt positif | Sujet, composition, lumière et détails recherchés |
| Prompt négatif | Défauts ou caractéristiques à éviter ; ne garantit pas leur suppression |
| Steps / Étapes | Nombre d'étapes d'échantillonnage ; davantage d'étapes ne garantit pas un meilleur rendu |
| CFG | Force du guidage textuel ; trop élevé peut donner un rendu artificiel |
| Sampler | Méthode d'échantillonnage ; DPM++ 2M constitue un point de départ |
| Scheduler | Planification du bruit ; Karras est proposé par les presets |
| Seed / Graine | Point de départ pseudo-aléatoire ; -1 demande une graine aléatoire |
| Width / Height | Dimensions de génération ; impact important sur la VRAM |
| Batch size | Images simultanées ; garder 1 sur 8 Go |
| Batch count | Nombre de générations successives |
| Hires fix | Seconde passe haute résolution, plus coûteuse en mémoire |
| Denoising strength | Intensité de modification en retouche ou seconde passe ; plus élevé = modification potentiellement plus forte |

Une graine identique ne garantit pas une reproduction exacte si le moteur, le modèle, le GPU, les extensions ou les autres réglages diffèrent.

## 6. Presets photographiques

Le panneau **Presets photo réaliste** contient 27 scènes :

| Groupe | Presets |
|---|---|
| Général et portraits | Général, Portrait, Portrait naturel, Portrait en pied, Studio professionnel, Mode / éditorial |
| Nature | Paysage, Nature / forêt, Mer / plage, Montagne, Neige / hiver, Coucher de soleil, Ciel étoilé, Animaux, Macro |
| Ville et architecture | Nuit / Ville, Intérieur, Architecture, Immobilier, Reportage / photo de rue |
| Objets et action | Automobile, Sport / action, Produit / objet, Cuisine / gastronomie, Bijoux / détail |
| Fêtes | Fêtes / feu d'artifice, Noël / Illuminations |

### Choisir qualité et format

| Profil | SDXL VRAM limitée : budget maximal indicatif |
|---|---:|
| Rapide | 589 824 pixels (~0,59 MP) |
| Équilibré | 786 432 pixels (~0,79 MP) |
| Détails | 1 048 576 pixels (~1,05 MP) |

Les dimensions réelles sont adaptées au format, arrondies et peuvent être inférieures au plafond. Les formats disponibles sont Selon le preset, Carré 1:1, Portrait 2:3, Paysage 3:2, Panoramique 16:9, Vertical 9:16 et Classique 4:3 ; certains rapports sont approchés par les dimensions arrondies.

En mode Automatique, les noms connus et la VRAM totale déterminent la famille et les profils. Pour les checkpoints inconnus, choisir la famille manuellement. Les modèles spéciaux ne doivent pas être forcés dans les profils standards.

| Modèle détecté | Équilibré : étapes de base | CFG de base |
|---|---:|---:|
| SDXL Base 1.0 | 32 | 5,5 |
| RealVisXL | 30 | 4,8 |
| Juggernaut XL | 32 | 5,0 |
| Realistic Vision | 28 | 6,5 |

Les portraits SDXL Base et RealVisXL abaissent légèrement le CFG. Les modes Rapide et Détails modifient les étapes. Ces valeurs sont proposées par le code, pas certifiées par une comparaison de qualité d'image.

### Fonctions avancées

- **Prévisualiser** : lire les dimensions, étapes, CFG et avertissements avant application.
- **Appliquer** : mettre à jour les champs natifs de génération, sans changer le checkpoint ni la graine.
- **Enrichir les prompts** : ajoute les indications photo et négatives du preset. Décocher pour garder exactement les descriptions.
- **Annuler le dernier preset** : restaurer les champs sauvegardés avant application ; les changements faits depuis peuvent être perdus.
- **Studio photo — objectif et lumière** : objectifs 24 à 200 mm, ouverture f/1.4 à f/11, lumière et détails. Ce sont des instructions textuelles, non une simulation optique physique.
- **Mes presets personnalisés** : enregistrer les réglages sous un nom unique, puis les charger. Jusqu'à 100 presets ; ni descriptions ni graines ni images enregistrées dans ce fichier.
- **Haute résolution** : facultative, 1,5×, refusée dans le profil SDXL VRAM limitée ; préférer l'agrandissement séparé.

## 7. Assistant FR et Intelligence+

### Assistant FR : traduction facultative

Fermer Forge, utiliser **Installer / actualiser Assistant FR**, relancer le moteur. Dans Assistant FR :

1. Télécharger le traducteur local OPUS-MT FR–EN (environ 301 Mo selon la notice précédente). Le téléchargement initial et ses dépendances nécessitent Internet.
2. Saisir la description positive et négative en français.
3. Cliquer sur Traduire localement ; vérifier le résultat anglais et le modifier si nécessaire.
4. Choisir le style, le profil GPU indicatif ou les réglages expert, puis Préparer les réglages.
5. Envoyer vers Texte vers image et contrôler les champs avant Générer.

Une fois le traducteur installé, la traduction est exécutée sur CPU, en mode local. Elle reste facultative ; en cas d'indisponibilité du téléchargement ou du modèle, rédiger directement en anglais. Le traducteur n'est pas un assistant conversationnel généraliste.

### Intelligence+ : composition guidée

Dans le nouvel onglet **Intelligence+**, Actualiser le cockpit affiche le checkpoint, le GPU, la VRAM libre, PyTorch et CUDA disponibles.

Dans l'assistant de création intelligent, renseigner Sujet, Détails libres, Éclairage, Cadrage, Ambiance, Scène, Famille du checkpoint, Qualité, Format et Graine. Cliquer sur **Composer et optimiser**. Vérifier le texte proposé, puis **Envoyer vers Texte vers image**. Le modèle actif ne change pas et la génération n'est pas lancée automatiquement.

Cet assistant assemble des règles photographiques et les presets connus. Il ne comprend pas librement les demandes comme un LLM, n'analyse pas les pixels de l'image et n'appelle pas d'API distante. La traduction automatique n'est pas intégrée à cet onglet : utiliser Assistant FR si nécessaire.

## 8. Studio Photo et Photo Intelligence

### Studio Photo FR : retouche et métadonnées

Importer une image PNG, JPEG ou WebP, jusqu'à 36 MP. Si les paramètres Forge sont intégrés dans le fichier, le bouton de reprise permet de les transférer vers Texte vers image. Vérifier le modèle et les champs proposés.

Pour une correction précise, utiliser **Corriger une zone : mains, yeux, visage (Inpaint)** ; peindre uniquement le défaut dans l'interface native et choisir la zone masquée. Commencer vers 0,35 à 0,50 de débruitage. Image vers image permet une retouche plus globale.

Pour les visages, choisir CodeFormer ou GFPGAN si disponible. Commencer à 25 % de mélange, comparer l'original et le résultat. Cette restauration peut changer les traits ; limite de 12 MP.

### Photo Intelligence : masque proposé ou manuel

1. Importer une image (maximum 12 MP).
2. Choisir **Visage** ou **Main**.
3. Choisir Détection locale ou Zone manuelle. En automatique, indiquer le numéro de zone détectée.
4. En manuel, définir les limites du rectangle en pourcentages de l'image : gauche, haut, droite, bas.
5. Cliquer sur **Prévisualiser la zone** et vérifier le masque rose. Si le rectangle ne correspond pas au défaut, modifier les coordonnées et prévisualiser de nouveau.
6. Sélectionner la famille réelle du checkpoint et le débruitage. Commencer à 0,35 (plage 0,15–0,60).
7. Ajouter au besoin une description anatomique ciblée en anglais, régler la graine et cliquer sur **Retoucher la zone validée**.
8. Comparer le résultat et conserver seulement celui qui convient.

Le visage est détecté via une cascade frontale OpenCV si disponible. La détection des mains utilise MediaPipe seulement si son API compatible est déjà installée ; aucune dépendance nouvelle n'est installée automatiquement. Sinon utiliser le rectangle manuel. Une seule zone est traitée par passage. Les pixels hors du masque sont conservés par composition. L'original n'est pas écrasé.

La retouche est une proposition générative : elle peut introduire des défauts, modifier les traits ou les doigts. Elle ne garantit ni la correction anatomique ni la conservation de l'identité.

## 9. Creative Studio PRO et LoRA

Un LoRA adapte un modèle compatible à un style, un objet ou une caractéristique. Il ne remplace pas le checkpoint principal.

Dans **Creative Studio PRO > Bibliothèque LoRA / ControlNet** :

1. Choisir LoRA et actualiser la bibliothèque.
2. Pour ajouter un modèle, choisir un fichier .safetensors d'une source de confiance, vérifier sa licence et sa famille.
3. Cliquer sur Importer sans écraser. Le contrôle porte sur la structure du fichier et l'espace disque, pas sur sa provenance ni sur sa compatibilité sémantique.
4. Actualiser également le menu LoRA natif de Forge.
5. Sélectionner le modèle local (nom unique), choisir un poids, par exemple 0,70, et préparer le tag.
6. Copier le tag dans le prompt natif, par exemple <lora:portrait_v1:0.70>. Ce nom est un exemple fictif ; utiliser le nom de son modèle réel.

Les fichiers existants ne sont pas écrasés. Les anciens formats sont inventoriés, mais cet outil n'importe que les safetensors (12 Gio max). Les noms ambigus sont écartés. Le poids autorisé va de 0 à 1,5 ; commencer modérément et respecter les indications du créateur du LoRA.

## 10. ControlNet

ControlNet guide la composition à partir d'une image de référence ou d'une représentation de sa structure.

| Objectif | Type | Poids indicatif | Début / fin |
|---|---|---:|---:|
| Contours | Canny | 0,75 | 0 / 0,85 |
| Profondeur | Depth | 0,70 | 0 / 0,85 |
| Pose humaine | OpenPose | 0,80 | 0 / 0,90 |
| Architecture | Lineart | 0,65 | 0 / 0,80 |

1. Importer si nécessaire un ControlNet compatible via la bibliothèque locale.
2. Dans l'Assistant ControlNet, choisir l'objectif et la famille, puis Préparer le guide ControlNet.
3. Ouvrir **ControlNet Integrated** dans Texte vers image ou Image vers image.
4. Ouvrir l'unité 0, charger la référence et activer Enable.
5. Choisir le type, le préprocesseur approprié, vérifier son aperçu et sélectionner un modèle ControlNet correspondant réellement au checkpoint.
6. Appliquer le poids et l'intervalle proposés, activer Pixel Perfect si adapté et disponible, puis générer.
7. Ajuster progressivement le poids selon le résultat.

L'assistant est un guide : il ne charge pas automatiquement les modèles et ne configure pas les unités à votre place. Les candidats sont filtrés par nom, sans certification de compatibilité. Des poids de préprocesseurs peuvent être téléchargés par le moteur au premier usage.

## 11. Agrandissement 4K et 8K

| Mode | Enveloppe paysage 16:9 | Enveloppe portrait |
|---|---|---|
| 4K | 3840 × 2160 | 2160 × 3840 |
| 8K | 7680 × 4320 | 4320 × 7680 |

Les proportions sont conservées : une image carrée en 8K atteint au maximum 4320 × 4320. Un agrandissement n'est pas une génération native à cette résolution.

### Méthode classique (Studio Photo FR)

Sélectionner la photo originale ou le visage retouché, choisir 4K/8K et un agrandisseur IA disponible. Le Studio effectue un passage natif puis un ajustement Lanczos si nécessaire. Des limites de taille intermédiaire protègent la mémoire ; si l'image est trop grande, utiliser la méthode par tuiles.

### Méthode par tuiles (Creative Studio PRO)

1. Ouvrir Ultra HD / IA par tuiles, importer l'image.
2. Sélectionner un agrandisseur natif disponible de facteur 2×, 3× ou 4× ; par exemple R-ESRGAN 4x+ s'il apparaît dans la liste.
3. Choisir 4K ou 8K et une taille de tuile : 128, 256, 384 ou 512 pixels source.
4. Régler la marge de contexte (8 à 64 px). Sur 8 Go, commencer à 256 px et 24 px de marge.
5. Cliquer sur Agrandir par tuiles. Lire le rapport indiquant le nombre de tuiles, la résolution native et la résolution de sortie.
6. Vérifier les raccords et télécharger ou enregistrer le résultat depuis l'interface.

Les tuiles utilisent une marge de contexte, puis sont recadrées et assemblées. Cette méthode vise à réduire la mémoire de calcul, sans garantir l'absence de raccords ni d'erreur CUDA. L'assemblage est plafonné à 40 MP et 256 tuiles ; le code peut réduire la source avant traitement ou appliquer Lanczos à la fin. Les agrandisseurs peuvent télécharger leurs poids au premier usage. L'original n'est pas écrasé.

## 12. Galerie et historique

Dans Intelligence+ > Galerie et historique local :

1. Choisir 20, 50 ou 100 miniatures, saisir éventuellement une partie du nom de fichier.
2. Cliquer sur Actualiser les images récentes.
3. Sélectionner une création dans la liste.
4. Examiner son aperçu et ses paramètres d'origine.
5. Cliquer sur Réutiliser les réglages dans Texte vers image si les métadonnées sont exploitables, vérifier les réglages puis générer manuellement.

La galerie lit les dossiers de sortie configurés dans Forge pour les échantillons et grilles. Elle n'enregistre pas de journal indépendant et ne modifie ni ne supprime les originaux. Les résultats représentent les fichiers présents, pas un historique exhaustif des générations supprimées ou non sauvegardées.

Limites : parcours de 20 000 fichiers, fichiers de 100 Mio maximum, images de 40 MP maximum, liens et jonctions ignorés. Les aperçus sont redimensionnés. Les fichiers sans paramètres Forge ne permettent pas leur reprise. Garder l'interface privée si les images le sont.

## 13. Performance et diagnostic

### Diagnostic Windows

Le bouton Diagnostic GPU / RAM / VRAM affiche, selon les capacités de nvidia-smi, le nom du GPU, le pilote, la charge, la température, la VRAM utilisée/libre, la RAM libre et l'espace disque. Les mesures sont actualisées périodiquement et peuvent être copiées.

Les valeurs GPU sont globales, tous programmes confondus. Une mesure non disponible n'est pas égale à zéro. Le diagnostic ne change ni la fréquence ni la tension du GPU.

### Benchmark de génération

Dans **Performance FR**, sélectionner le checkpoint standard approprié puis Actualiser les mesures. Choisir la famille réelle, Rapide ou Équilibré, et 1 ou 3 générations. Cliquer sur Lancer le benchmark réel.

Le test utilise une scène fixe (pomme rouge sur une table), graine 123456, DPM++ 2M / Karras, une image par passe, sans Hires. Il produit un rapport JSON à copier : temps des générations, médiane, GPU, CUDA, VRAM initiale, dimensions, étapes et profil.

Le premier passage peut inclure le chargement du modèle. Comparer uniquement des tests avec modèle, dimensions, étapes, extensions et autres réglages identiques. Le benchmark utilise les options natives de non-enregistrement des images ; des extensions tierces peuvent modifier ce comportement.

### Conseils pour 8 Go de VRAM

Pour RTX 2060 SUPER ou RTX 4060 Laptop 8 Go, commencer en SDXL VRAM limitée, Rapide ou Équilibré, une image à la fois et Hires désactivé. Fermer les autres programmes utilisant le GPU. Augmenter progressivement la résolution. Si nécessaire, revenir à SD 1.5 et agrandir séparément.

Forge gère sa mémoire ; ces conseils n'appliquent ni overclocking ni changement automatique de précision. La VRAM libre avant un test ne garantit pas l'absence d'OOM.

## 14. Exemples pratiques

Les prompts suivants sont des points de départ à modifier. Ils ne constituent pas des images générées ou des résultats testés.

### Portrait naturel

Prompt : a candid portrait of an adult outdoors, subtle skin texture, diffuse daylight, relaxed expression, authentic colors

Preset Portrait naturel, Automatique, Équilibré, Portrait 2:3. Générer une image, puis comparer la peau et les yeux. Si un défaut subsiste, utiliser Photo Intelligence sur la zone.

### Illuminations de Noël

Prompt : a giant real Christmas tree in a public square at night, warm white lights, glass ornaments, winter coats, natural reflections, documentary photography

Preset Noël / Illuminations, Équilibré, Portrait 2:3. Vérifier les aiguilles, les reflets et l'exposition. Réduire les termes de lumière si le rendu devient artificiel.

### Architecture réaliste

Prompt : contemporary house photographed from street level, realistic brick and glass, straight vertical lines, cloudy daylight, natural shadows

Preset Architecture, Paysage 3:2. Si une image de référence doit guider la géométrie, utiliser l'Assistant ControlNet Lineart ou Canny, avec un modèle compatible.

### Retouche puis agrandissement

Importer une photo dans Photo Intelligence, corriger une zone à 0,35, comparer le résultat. Importer la version retenue dans Creative Studio PRO, choisir 4K, 256 px et marge 24 px. Ne passer à 8K qu'après validation du résultat 4K et de la mémoire disponible.

## 15. Dépannage

| Symptôme | Vérification et action |
|---|---|
| Forge non installé | Choisir le dossier parent correct et vérifier run.bat, update.bat et webui/launch.py ; sinon installer |
| Console ouverte, navigateur absent | Lire la console et ouvrir l'URL qu'elle indique ; attendre que le moteur soit réellement prêt |
| Téléchargement interrompu | Relancer le même modèle pour tenter la reprise ; vérifier la connexion, la place libre et le journal |
| SHA256 incorrect | Ne pas forcer l'installation. Vérifier la source et signaler le nom du modèle ; conserver le fichier mis à part pour diagnostic si nécessaire |
| Fichier du même nom différent | Aucun écrasement automatique. Vérifier l'origine et sauvegarder le fichier existant avant toute intervention manuelle |
| CUDA indisponible | Vérifier le pilote NVIDIA, nvidia-smi et les erreurs PyTorch dans la console |
| Out of memory | Réduire résolution et batch, désactiver Hires, fermer les applications GPU ; tester SD 1.5 |
| Modèle non reconnu par les presets | Choisir manuellement la famille si le modèle standard est connu ; éviter de forcer les modèles spéciaux |
| Presets ou onglets absents | Fermer Forge, Installer / actualiser les presets et Studio FR, puis relancer ; consulter les erreurs d'import Python |
| Assistant FR absent | Installer / actualiser Assistant FR séparément, relancer et télécharger son traducteur si nécessaire |
| Traduction indisponible | Vérifier les fichiers du traducteur et le journal ; saisir le prompt en anglais en attendant |
| Détection de main ou visage impossible | Utiliser Zone manuelle et vérifier le masque proposé |
| ControlNet ne fonctionne pas | Vérifier compatibilité, modèle, préprocesseur, Enable, référence et messages natifs |
| LoRA absent | Actualiser les listes natives, vérifier le dossier configuré et les doublons de noms |
| Agrandissement trop gourmand | Choisir 4K, réduire la source ou les tuiles ; contrôler RAM et VRAM |
| Galerie vide | Vérifier les dossiers de sortie et l'enregistrement des images ; actualiser la galerie |
| Thème illisible | Fermer Forge, choisir Thème Forge standard, relancer |
| Erreur Process completed with exit code 1 sur GitHub | Ouvrir le job Actions et lire la première étape en échec. Ce code seul n'identifie pas la cause |

Pour une demande d'assistance, transmettre la version, le GPU, la VRAM, le checkpoint, le message exact, la procédure qui reproduit l'erreur et les extraits utiles de maintenance.log ou de la console. Masquer les informations personnelles et les chemins sensibles avant publication.

## 16. Sauvegarde et mises à jour

Fermer Forge et le gestionnaire avant sauvegarde. Dans le dossier de données sélectionné, conserver au minimum :

| Élément | Emplacement standard |
|---|---|
| Checkpoints, LoRA et autres modèles | Forge/webui/models/ |
| Créations | Forge/webui/outputs/ (et dossiers personnalisés) |
| Réglages | Forge/webui/config.json et ui-config.json |
| Presets personnels | Forge/webui/extensions/forge-photo-presets-fr/custom_presets.json |
| Assistant FR / traduction | Forge/webui/extensions/forge-windows-fr/ |
| Journaux | maintenance.log |

Les chemins peuvent différer si le moteur a été configuré autrement. Sauvegarder aussi les extensions, styles et fichiers personnels nécessaires. Les sauvegardes .before-forge-fr, .before-forge-photo et .before-forge-sdxl sont des copies de configuration initiale ; elles ne remplacent pas une sauvegarde complète.

Pour mettre à niveau le **gestionnaire communautaire**, télécharger le nouveau Setup depuis Releases, vérifier le SHA256, fermer Forge et réinstaller dans le même dossier. Pour mettre à jour le **moteur officiel**, utiliser Mettre à jour. Il s'agit de deux opérations différentes.

Réparer peut conserver un dossier incomplet sous Forge-backup- suivi d'un identifiant, puis réinstaller le moteur. La récupération des anciens modèles et réglages depuis cette sauvegarde est manuelle. Vérifier les données avant toute suppression. Le programme de désinstallation du gestionnaire prévoit de conserver le moteur et les données, mais réaliser une sauvegarde avant de désinstaller.

## 17. Confidentialité et validation

La génération s'effectue localement après installation des dépendances. Des téléchargements sont nécessaires pour le moteur, les modèles, certains préprocesseurs, le traducteur et les agrandisseurs. L'édition classique ne fournit pas un mode réseau bloqué garanti. Ne pas exposer Forge via une adresse publique, un partage ou un accès réseau non maîtrisé, particulièrement lorsque la galerie contient des images privées.

Les photographies produites par IA ne sont pas des preuves photographiques d'événements réels. Respecter les licences, la confidentialité, le consentement et les droits des personnes représentées.

### État de validation v0.14.0

| Contrôle | État |
|---|---|
| Compilation Windows et création du Setup | Réussies |
| Vérifications de syntaxe PowerShell/Python | Réussies dans la CI |
| Tests de localisation, presets, géométrie, import, benchmark et galerie | Réussis dans la CI |
| Installation silencieuse du gestionnaire (smoke test) | Réussie dans la CI |
| Installation complète des checkpoints et reprise HTTP réelle | À valider sur Windows |
| Interfaces réelles Forge, détection MediaPipe, générations CUDA, qualité des retouches et raccords de tuiles | À tester sur le matériel cible |

Les tests CI ne téléchargent pas les checkpoints multi-Go et ne réalisent pas de génération sur GPU. Les réglages proposés et les résultats des modules dépendent du moteur officiel, des modèles et des dépendances réellement installés.

### Liens utiles

- [Page principale Forge Windows 11 Cyberpunk](https://github.com/philippe015/Forge-Windows-11)
- [Téléchargement v0.14.0](https://github.com/philippe015/Forge-Windows-11/releases/tag/v0.14.0)
- [Code source de la v0.14.0](https://github.com/philippe015/Forge-Windows-11/tree/v0.14.0)
- [Compilation validée](https://github.com/philippe015/Forge-Windows-11/actions/runs/47126513040)
- [Moteur Forge officiel](https://github.com/lllyasviel/stable-diffusion-webui-forge)
- [Stability AI SDXL Base](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0)
- [Signalement d'anomalies](https://github.com/philippe015/Forge-Windows-11/issues)

---

**FORGE // CYBERPUNK INTELLIGENCE+ — by Philou Cyberpunk**

Notice communautaire française · v0.14.0 · Windows 11 classique.
