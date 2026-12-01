# FORGE // CYBERPUNK EDITION
**by Philou Cyberpunk — Notice utilisateur v0.10.0 FR — 01.12.2026**

Windows 11 • Version classique non portable

[ Télécharger Setup.exe](https://github.com/philippe015/Forge-Windows-11/releases/download/v0.10.0/Forge-Windows-11-Setup.exe) · [Publication et SHA-256](https://github.com/philippe015/Forge-Windows-11/releases/tag/v0.10.0)

*Transcription web de la notice utilisateur PDF en cinq pages.*

## 1. Installation & premier lancement

Cette notice concerne l’édition communautaire de Stable Diffusion WebUI Forge, personnalisée par Philou Cyberpunk. Elle installe un gestionnaire Windows et permet de préparer le moteur IA local, les modèles et les outils photo.

### Configuration conseillée

| Composant | Configuration |
|---|---|
| Système | Windows 11 x64 ; pilote NVIDIA compatible CUDA |
| Mémoire | 16 Go de RAM conseillés ; 8 Go de VRAM pour SDXL |
| Stockage | 50 Go libres conseillés, davantage pour plusieurs modèles |
| Connexion | Internet à l’installation et aux premiers téléchargements |

### Installer la version classique

1. **Télécharger le fichier EXE.** Forge-Windows-11-Setup.exe depuis la publication GitHub v0.10.0. Ne pas utiliser le ZIP nomade.
2. **Exécuter le programme d’installation.** Choisir le dossier de destination. Pour une mise à jour, conserver le même dossier. Le raccourci du bureau permet de rouvrir le gestionnaire.
3. **Préparer le moteur.** Dans le gestionnaire, cliquer sur Installer Forge si le moteur est absent. Laisser le téléchargement, l’extraction et la préparation se terminer.
4. **Choisir un modèle puis lancer.** Installer un modèle après lecture de sa licence (section 2). Cliquer sur Lancer Forge ; ouvrir l’interface locale indiquée dans la console (souvent http://127.0.0.1:7860).

> **À savoir :** l’EXE ne contient pas le moteur ni les poids IA multi-Go. Il n’est pas signé numériquement ; vérifier sa provenance et, si nécessaire, son SHA-256 via le fichier SHA256SUMS.txt publié avec la version.

## 2. Gestionnaire & modèles IA

### Quatre espaces de travail

| Espace | Fonction |
|---|---|
| 01 / Moteur | Installer, mettre à jour ou réparer Forge. |
| 02 / Modèles IA | Télécharger les checkpoints et lire leurs licences. |
| 03 / Création | Lancer Forge, installer les presets, le Studio et l’Assistant FR. |
| 04 / Interface | Langue, thèmes, images, journal et versions GitHub. |

### Quel modèle installer ?

| Modèle | Usage conseillé |
|---|---|
| RealVisXL V5.0 FP16 | SDXL : portraits, scènes naturelles, photoréalisme. Environ 6,94 Go. |
| Juggernaut XL v9 | SDXL : photo éditoriale et scènes complexes. Environ 7,11 Go. |
| Realistic Vision V6 + VAE | SD 1.5 : modèle plus léger, environ 2,47 Go avec VAE. |
| SDXL 1.0 / SD 1.5 / Refiner | Modèles de base ; Refiner est un complément SDXL, pas le premier modèle à choisir. |

1. **Installer un checkpoint.** Ouvrir Modèles photoréalistes, choisir un modèle, lire la licence et l’accepter. Le gestionnaire contrôle l’empreinte SHA-256 du fichier avant installation.
2. **Activer le checkpoint.** Relancer Forge ou actualiser la liste des checkpoints dans son interface, puis sélectionner le modèle téléchargé. Pour Realistic Vision, utiliser le VAE associé ou la sélection automatique.

> **Conseil RTX 4060 Laptop 8 Go :** commencer avec RealVisXL et le profil SDXL VRAM limitée, une image à la fois. Si la mémoire est insuffisante, diminuer les dimensions ou utiliser Realistic Vision.

## 3. Créer une photographie

27 presets • qualité et format • réglages automatiques

1. **Ouvrir Texte vers image.** Sélectionner le checkpoint. Saisir une description précise, de préférence en anglais pour les modèles cités. Le prompt négatif permet d’indiquer les défauts à éviter.
2. **Appliquer un preset.** Ouvrir Presets photo réaliste, choisir la scène, la famille Automatique (ou manuelle), la qualité et le format. Prévisualiser les réglages, puis appliquer. Le modèle actif ne change pas.
3. **Générer.** Cliquer sur Générer. Comparer le résultat et ajuster le prompt, les dimensions ou la graine. Annuler le dernier preset restaure les champs précédents, y compris les prompts.

### Les trois niveaux SDXL / VRAM limitée

| Qualité | Budget maximal indicatif | Usage |
|---|---|---|
| Rapide | ~0,59 MP | Essais de composition |
| Équilibré | ~0,79 MP | Usage courant |
| Détails | ~1,05 MP | Rendu plus fin, plus lent |

Formats : selon le preset, carré 1:1, portrait 2:3, paysage 3:2, panoramique 16:9, vertical 9:16 et classique 4:3. Les dimensions sont adaptées à la famille de modèle et arrondies.

### Exemple : illuminations de Noël

**Prompt à copier :**

> A giant real Christmas tree in a public square at night, warm white lights, glass ornaments, people in winter coats, natural reflections, documentary photography.

Preset : Noël / Illuminations · Équilibré · Portrait 2:3 · Haute résolution désactivée.

L’option Enrichir les prompts ajoute des indications photo et négatives. La décocher pour conserver le texte exact. Dans Mes presets personnalisés, enregistrer les réglages sous un nom unique puis les recharger ; les prompts et les graines ne sont pas enregistrés.

## 4. Studio Photo FR & retouche

Optique simulée • correction locale • haute définition

### Studio photo dans les presets

Dans Texte vers image > Presets photo réaliste > Studio photo — objectif et lumière, choisir l’objectif, l’ouverture, l’éclairage et les détails à privilégier. Appliquer les réglages pour enrichir le prompt.

| Réglage | Exemples |
|---|---|
| Objectif | 24 mm grand-angle, 35 mm reportage, 85 mm portrait, 100 mm macro, 200 mm téléobjectif. |
| Ouverture | f/1.4 à f/11 : profondeur de champ suggérée. |
| Éclairage | Naturel, heure dorée, softbox, nuit, ciel couvert, contre-jour. |
| Détails | Peau et yeux, mains, textures. |

### Retoucher une image existante

1. **Importer la photo.** Dans l’onglet Studio photo FR, charger un PNG, JPEG ou WebP. Les paramètres Forge peuvent être réutilisés si les métadonnées d’origine sont présentes.
2. **Corriger une zone.** Envoyer vers Inpaint pour masquer la main, les yeux ou une autre zone. Commencer avec un débruitage de 0,35 à 0,50 et un prompt ciblé. Ce n’est pas une correction automatique des mains.
3. **Restaurer un visage.** Choisir CodeFormer ou GFPGAN si disponible. Le mélange à 25 % est un point de départ ; comparer avec l’original, car les traits peuvent changer.

### Agrandir en haute définition

Choisir 4K ou 8K, un agrandisseur IA disponible et la source (original ou visage retouché), puis cliquer sur Agrandir. Le premier usage peut télécharger des poids. Les enveloppes UHD sont 3840 × 2160 et 7680 × 4320 ; les proportions sont conservées.

> **Limites :** un passage IA est suivi, si nécessaire, d’une interpolation Lanczos. Ce n’est pas une génération native 8K. Sur 8 Go de VRAM, tester d’abord la 4K. Les réglages optiques sont des indications textuelles, pas une simulation physique.

## 5. Dépannage & maintenance

### Résoudre les erreurs courantes

| Problème | Action |
|---|---|
| Forge non installé | Dans le gestionnaire, sélectionner le dossier parent qui contient `Forge/run.bat`, `Forge/update.bat` et `Forge/webui/launch.py`, ou installer le moteur. |
| Erreur de téléchargement / SHA-256 | Vérifier Internet, la place disque et le Journal. Ne pas contourner le contrôle SHA-256 ni écraser un modèle existant. |
| CUDA / mémoire insuffisante | Vérifier le pilote NVIDIA, fermer les autres applications GPU, réduire la résolution, choisir Rapide et désactiver Hires. |
| Presets / Studio absents | Fermer Forge et sa console. Cliquer sur Installer / actualiser les presets et Studio FR puis relancer. |
| Thème Cyberpunk illisible | Fermer Forge, choisir Thème Forge standard, puis relancer. Réactiver le thème Cyberpunk si souhaité. |
| Assistant FR absent | Fermer Forge, installer / actualiser Assistant FR. Télécharger le traducteur local dans son onglet si nécessaire. |

### Sauvegarder et mettre à jour

Avant une mise à jour ou une réparation, fermer Forge et sauvegarder le dossier de données. Les modèles sont généralement dans `Forge/webui/models`, les images dans `Forge/webui/outputs`, et les presets personnels dans `Forge/webui/extensions/forge-photo-presets-fr/custom_presets.json`. Conserver aussi config.json et ui-config.json.

Le gestionnaire est désinstallable sans suppression prévue du moteur et des données ; vérifier la sauvegarde avant toute intervention. L’option Réparer peut déplacer un dossier incomplet vers une sauvegarde.

### Liens et assistance

- [Publication v0.10.0](https://github.com/philippe015/Forge-Windows-11/releases/tag/v0.10.0) et [SHA256SUMS.txt](https://github.com/philippe015/Forge-Windows-11/releases/download/v0.10.0/SHA256SUMS.txt)
- [Signaler un problème sur GitHub](https://github.com/philippe015/Forge-Windows-11/issues)
- [Moteur Forge officiel](https://github.com/lllyasviel/stable-diffusion-webui-forge)

Joindre le journal, la version, le modèle, le GPU et le message exact. La compilation Windows est validée ; le rendu graphique v0.10.0 et les performances GPU ne sont pas certifiés par les tests CI.

---

**NOTICE UTILISATEUR / v0.10.0 FR / by Philou Cyberpunk**
