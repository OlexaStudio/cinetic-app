# Cinetic — manuel d'utilisation

**Langues :** [Українська](manual.uk.md) · [English](manual.en.md) · [Deutsch](manual.de.md) · [Français](manual.fr.md) · [Italiano](manual.it.md) · [Español](manual.es.md)

Cinetic est une application macOS qui crée de courts films promo à partir de code. Vous remplissez un formulaire et cliquez sur « Créer le film ». Claude Code, avec le skill [cinetic](https://github.com/Leonxlnx/cinetic), travaille alors en arrière-plan : il imagine l'idée, anime, ajoute le son et fait le rendu de la vidéo finale. Aucun terminal n'est nécessaire.

---

## 1. Prérequis

| Quoi | Pourquoi |
|---|---|
| macOS 13 Ventura ou plus récent (Apple Silicon ou Intel) | exigé par Claude Code |
| Une offre Claude payante : Pro, Max, Ultra, Team, Enterprise, ou un compte Console avec clé API | l'offre gratuite n'inclut pas Claude Code ; l'utilisation est facturée sur votre compte |
| [Claude Code](https://code.claude.com/docs) | c'est lui qui fait le film |
| Node.js 22+ | le skill cinetic et [Remotion](https://www.remotion.dev) |
| Python 3.11+ | la fenêtre de l'application et les scripts audio du skill |
| ffmpeg 6+ | rendu, miniatures, export |
| ~3 Go pour l'installation + ~1–1,5 Go par film | chaque film a son propre projet Remotion avec ses paquets (`node_modules`) |
| Internet | Claude, paquets, musique et logos |

Un film prend environ **1 à 2 heures** et consomme une bonne part de vos quotas Claude. Selon les mesures de l'auteur du skill, une exécution dure en moyenne ~95 minutes et utilise ~626 000 tokens.

## 2. Installation pas à pas

### Application prête (recommandé, sans Terminal)

1. Téléchargez `Cinetic-<version>.dmg` sur la page [Releases](https://github.com/OlexaStudio/cinetic-app/releases/latest), ouvrez-le et glissez **Cinetic** sur le dossier **Applications** dans la même fenêtre.
2. Ouvrez Cinetic depuis Applications. macOS indique qu’il **« n’a pas pu vérifier »** l’app : elle est gratuite et n’est pas signée avec un Apple Developer ID payant. C’est normal ; il suffit de l’autoriser **une fois** :
   - **macOS 15 Sequoia et plus récent :** « Terminé » → **Réglages Système → Confidentialité et sécurité** → faites défiler jusqu’à « Sécurité » → **« Ouvrir quand même »** → mot de passe ou Touch ID → de nouveau **« Ouvrir quand même »** ;
   - **macOS 13–14 :** dans Applications, Contrôle-clic (ou clic droit) sur Cinetic → **Ouvrir** → **Ouvrir**.

   Si macOS indique que l’app « est endommagée », ou s’il n’y a pas de bouton, exécutez une fois dans le Terminal `/usr/bin/xattr -dr com.apple.quarantine /Applications/Cinetic.app`.
3. **Premier lancement.** Cinetic vérifie ce qui manque et propose de l’installer : Python et paquets, Node.js 22, ffmpeg, Claude Code et le skill cinetic. Tout va dans votre dossier personnel (`~/.local`, `~/.venvs/cinetic`, `~/.claude/skills`), sans mot de passe administrateur ni Terminal : environ 1,5 Go et 10 à 20 minutes. Chaque étape envoie une notification ; le journal est dans `~/Movies/Cinetic/.setup.log`. Ce qui est déjà installé (votre Claude Code, par exemple) n’est pas réinstallé.
4. Ensuite le navigateur s’ouvre : connectez-vous à un compte Claude avec une **offre payante** (Pro, Max ou supérieure), ou choisissez Console si vous avez une clé API. Cinetic ne fonctionne pas avec l’offre gratuite.

**Mise à jour :** téléchargez le nouveau DMG et glissez Cinetic dans Applications en remplaçant l’ancien. **Désinstallation :** glissez Cinetic dans la Corbeille ; les composants sont dans `~/.venvs/cinetic`, `~/.local/share/cinetic`, `~/.local/bin` et `~/.claude/skills/cinetic*`.

### Par le Terminal (pour les développeurs)

L'ensemble prend 20 à 40 minutes ; sur les Mac Intel, cela peut être plus long à cause de ffmpeg (voir l'étape 4). Le Terminal ne sert qu'à l'installation ; ensuite, Cinetic est une application comme les autres.

### Étape 0. Connaître votre Mac

Menu  → **À propos de ce Mac**.
- **macOS** doit être en version 13 ou plus récente.
- **Puce :** « Apple M1/M2/M3/M4… » signifie Apple Silicon, « Intel » signifie Intel. Quelques étapes ci-dessous en dépendent.

### Étape 1. Ouvrir le Terminal

Appuyez sur ⌘ Espace, tapez **Terminal**, puis Entrée.

Pour exécuter les commandes de ce manuel : copiez une ligne, collez-la dans le Terminal (⌘ V) et appuyez sur Entrée. Si le Terminal demande un mot de passe, c'est celui de votre Mac ; rien ne s'affiche pendant la saisie, c'est normal.

### Étape 2. Outils de développement Apple (git et compilateurs)

```bash
xcode-select --install
```
Une fenêtre s'ouvre : cliquez sur **Installer** et patientez 5 à 15 minutes. Si le Terminal affiche `already installed`, l'étape est déjà faite.

Vérification : `git --version` affiche une version, par exemple `git version 2.50.1`.

### Étape 3. Homebrew (gestionnaire de paquets)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```
Le script demande votre mot de passe et d'appuyer sur Entrée. À la fin, il affiche un bloc **Next steps**.

**Apple Silicon uniquement :** exécutez les deux commandes de ce bloc pour que le Terminal trouve `brew` :
```bash
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv)"
```

Vérification : `brew --version`.

### Étape 4. Node.js, Python et ffmpeg

```bash
brew install node python@3.12 ffmpeg
```

Vérification :
```bash
node -v                 # v22 ou plus récent
python3.12 --version    # Python 3.12.x
ffmpeg -version | head -1
```

**Mac Intel et ffmpeg.** Sur Intel, Homebrew compile souvent les dépendances de ffmpeg depuis les sources, ce qui peut prendre des heures. Si `brew install` reste longtemps sur `Building…`, appuyez sur Ctrl+C puis :
- installez sans ffmpeg : `brew install node python@3.12` ;
- si le Mac a déjà un ffmpeg 6+ (par exemple dans Jellyfin), créez simplement un lien :
  ```bash
  ln -s /Applications/Jellyfin.app/Contents/MacOS/ffmpeg /usr/local/bin/ffmpeg
  ln -s /Applications/Jellyfin.app/Contents/MacOS/ffprobe /usr/local/bin/ffprobe
  ```
- ou laissez `brew install ffmpeg` tourner pendant la nuit.

### Étape 5. Claude Code

L'installateur officiel (se met à jour tout seul) :
```bash
curl -fsSL https://claude.ai/install.sh | bash
```
Il n'affiche rien pendant le téléchargement, c'est normal. Une fois terminé, **ouvrez une nouvelle fenêtre de Terminal** (⌘ N) et vérifiez :
```bash
claude --version
```

Si vous voyez `command not found: claude`, ajoutez le dossier d'installation au PATH puis vérifiez à nouveau :
```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
```

**Connexion :** lancez `claude` ; une page de connexion s'ouvre dans le navigateur. Connectez-vous avec votre compte Claude payant, revenez au Terminal et tapez `/exit`.

Vérification détaillée : `claude doctor`.

### Étape 6. Télécharger Cinetic

**Option A — avec git (recommandé, mises à jour plus simples) :**
```bash
git clone https://github.com/OlexaStudio/cinetic-app.git ~/cinetic-app
```

**Option B — en ZIP :** sur la page du dépôt, cliquez sur **Code → Download ZIP**, décompressez l'archive, renommez le dossier en `cinetic-app` et déplacez-le dans votre dossier personnel. Retirez ensuite la marque « téléchargé depuis Internet » :
```bash
xattr -dr com.apple.quarantine ~/cinetic-app
```

### Étape 7. Lancer l'installateur

```bash
cd ~/cinetic-app
./scripts/install.sh
```

Les lignes marquées ▸ montrent ce qui se passe :
1. vérification de macOS 13+, Claude Code, Node 22+ et Python 3.11+ ;
2. ffmpeg (installé via Homebrew s'il manque) ;
3. installation du skill cinetic : `npx skills add Leonxlnx/cinetic -g -a claude-code -y`. L'installateur de skills peut afficher un rapport de sécurité marqué **MEDIUM**. Il concerne la bibliothèque de sons que le skill télécharge ; Snyk évalue le risque réel comme faible (0,10) ;
4. l'environnement Python `~/.venvs/cinetic` et ses paquets (quelques centaines de Mo, 5 à 15 minutes) ;
5. la copie de `Cinetic.app` dans `~/Applications`.

Si vous voyez `permission denied`, exécutez `chmod +x scripts/*.sh` et relancez.

### Étape 8. Vérifier que tout est en place

```bash
./scripts/check.sh
```
Chaque ligne doit porter un ✓ vert, et la dernière doit indiquer **All set**. Chaque ✖ rouge est accompagné de la commande qui corrige le problème.

### Étape 9. Premier lancement

1. ⌘ Espace → **Cinetic** → Entrée. Pour l'avoir sous la main, faites glisser son icône dans la partie permanente du Dock.
2. Si macOS bloque l'ouverture : **Réglages Système → Confidentialité et sécurité → « Ouvrir quand même »**, ou exécutez :
   `xattr -dr com.apple.quarantine ~/Applications/Cinetic.app`
3. **Premier film de test :** 10 s, mode rapide, une ligne de description. En 30 à 60 minutes, vous saurez que toute la chaîne fonctionne.

### Mettre à jour

```bash
cd ~/cinetic-app && git pull && ./scripts/install.sh
```
Vos films et réglages dans `~/Movies/Cinetic` ne sont pas touchés. Le skill cinetic se met à jour avec la même commande `npx skills add …` (lancée par `install.sh`). Claude Code installé via l'installateur officiel se met à jour tout seul.

### Désinstaller

```bash
rm -rf ~/Applications/Cinetic.app ~/.venvs/cinetic ~/cinetic-app
rm -rf ~/.claude/skills/cinetic ~/.claude/skills/cinetic-studio
```
Ne supprimez le dossier des films `~/Movies/Cinetic` que si vous n'avez plus besoin des vidéos. Les paquets Homebrew (`node`, `python@3.12`, `ffmpeg`) peuvent rester ou être retirés avec `brew uninstall`.

### Installation manuelle (sans le script)

Si vous voulez voir chaque étape, voici exactement ce que fait `install.sh` :
```bash
npx -y skills add Leonxlnx/cinetic -g -a claude-code -y
python3.12 -m venv ~/.venvs/cinetic
~/.venvs/cinetic/bin/pip install --upgrade pip
~/.venvs/cinetic/bin/pip install -r ~/cinetic-app/requirements.txt
mkdir -p ~/Applications ~/Movies/Cinetic
cp -R ~/cinetic-app/app/Cinetic.app ~/Applications/
```

### En cas de problème

| Ce que vous voyez | Que faire |
|---|---|
| `zsh: command not found: brew` | sur Apple Silicon, exécutez les deux commandes `shellenv` de l'étape 3 |
| `Node 18 found; the cinetic skill needs Node 22+` | `brew upgrade node` |
| `claude: command not found` | la commande PATH de l'étape 5, puis une nouvelle fenêtre de Terminal |
| l'installateur dit « Claude Code not found » alors qu'il est installé | ouvrez une nouvelle fenêtre de Terminal ou indiquez le chemin : `export CINETIC_CLAUDE=/chemin/vers/claude` |
| `Could not build wheels for llvmlite` (Intel) | les paquets n'ont pas été installés depuis le `requirements.txt` du dépôt, qui fixe des versions compatibles Intel ; relancez `install.sh` |
| `brew install ffmpeg` compile pendant des heures (Intel) | Ctrl+C et lien vers un ffmpeg prêt (étape 4) |
| l'application ne s'ouvre pas ou se ferme aussitôt | lisez `~/Movies/Cinetic/.app.log` ; vérifiez `~/.venvs/cinetic/bin/python -c "import webview"` |
| un bandeau « Composants manquants » dans la fenêtre | `./scripts/check.sh` indique ce qui manque |
| « l'application est endommagée » / « développeur non identifié » | la commande `xattr` de l'étape 9 |

## 3. La fenêtre

- **Panneau de gauche :** « Nouveau film », la galerie « Mes films » avec miniatures et statut (point vert : terminé, orange clignotant : en cours, rouge : échec), « Ouvrir le dossier ».
- **En haut à droite :** le sélecteur de thème (☀️ clair, 🌙 sombre, 🖥 système) et la langue de l'interface (UA, EN, DE, FR, IT, ES). Les deux choix sont mémorisés ; le thème change aussi le cadre de la fenêtre macOS.

## 4. Créer un film

### Ce que l'on promeut et description
Le nom du produit, du site ou de la marque (obligatoire) et une courte description : ce que c'est, pour qui, le message clé, 2–3 atouts. **La description peut être dans n'importe quelle langue.** La langue des textes dans le film se choisit séparément (voir plus bas).

### Photos & logo (facultatif)
- **Logo :** un fichier PNG, SVG ou JPG. Claude l'utilise comme marque et ne le redessine jamais.
- **Photos :** jusqu'à 30 fichiers (JPG, PNG, WebP, HEIC d'iPhone). Les miniatures apparaissent sur le formulaire ; supprimez-en une avec son ×.
- Les HEIC sont convertis automatiquement en JPG au lancement.
- Un « ! » jaune signifie que la photo fait moins de 1280 px et peut paraître floue dans le film.
- Claude construit le film autour de vos photos et ne les remplace jamais par des images de banque. Toutes les photos reçoivent un même étalonnage et sont mises en mouvement : travellings lents, masques, effet de « révélation », comparaisons avant/après. Une photo n'est écartée que si elle est floue à la taille où elle serait affichée, et Claude indique chaque photo écartée.
- **Conseil :** des photos lumineuses et nettes à partir de 1920 px, avec un sujet clair, donnent les meilleurs résultats. 5 à 10 bonnes photos valent mieux que 30 disparates.

### Type de film
| Type | Usage |
|---|---|
| Teaser de lancement | intrigue et idée clé |
| Boucle fonctionnalité | montre une fonctionnalité |
| Animation de logo | courte animation du logo (durée réglée sur 6 s) |
| Vertical réseaux | film vertical (le format passe en 9:16) |

### Format et durée
- **Formats :** 16:9 (YouTube, site web, 1920×1080), 9:16 (Reels, TikTok, Shorts, 1080×1920), 1:1 (fil, 1080×1080).
- **Durée :** 6, 10, 15, 20, 25 ou 30 s. Un film plus long demande un rendu proportionnellement plus long.

### Langues du texte à l'écran
- Choisissez-en une ou plusieurs : English, Українська, Deutsch, Français, Italiano, Español, עברית. Un numéro à côté de chaque langue choisie indique l'ordre ; **la première est la langue principale**.
- Le film est construit une fois dans la langue principale. Chaque langue supplémentaire est rendue dans son propre fichier, avec la même animation et le texte traduit. Les noms de marque ne sont pas traduits ; l'hébreu se lit de droite à gauche.
- Chaque langue supplémentaire représente un rendu de plus, environ +10 à 20 minutes.
- Les fichiers s'appellent `nom-uk.mp4`, `nom-en.mp4`, etc. Avec une seule langue, le fichier s'appelle simplement `nom.mp4`.

### Marque, couleurs, site web
- **Marque :** texte libre sur le style, la police et l'ambiance. Il prime sur le style par défaut.
- **Couleurs de marque :** accent et fond, choisis avec une pipette.
- **Site web :** un lien que Claude étudie pour reprendre le style de la marque.

### Son et musique
- **Son :** effets synchronisés au mouvement. Désactivé, le film est muet.
- **Musique → Auto :** Claude choisit dans la bibliothèque intégrée du skill : 39 morceaux au tempo et aux temps mesurés (31 de Mixkit, 8 sous CC BY), plus les effets sonores de Mixkit. Les morceaux sans obligation de crédit sont privilégiés ; tout crédit requis est inscrit dans `film/CREDITS.md`.
- **Musique → Perso :** choisissez votre propre morceau (MP3, WAV, M4A, AAC, AIFF, FLAC). Sa durée s'affiche à côté.
  - **Choix de l'extrait :** le script du skill mesure le tempo (BPM) et les temps, puis cherche un point de départ où le moment fort du film tombe sur une montée de la musique. Coupes et mouvements tombent sur le temps. La fin est uniquement musicale : elle s'estompe ou s'arrête, et les 0,5 à 1 dernières secondes sont silencieuses.
  - **Champ « Commencer à » :** vide, Claude choisit le départ. `1:05` ou `65` fait démarrer le morceau exactement là.
  - **Durée :** le morceau doit être plus long que le film, d'au moins 10 à 15 s. Inutile de le couper à la durée du film ; le reste est retiré. S'il n'y a pas assez de musique à partir du point choisi, l'application ne démarre pas et affiche une indication.

**Licences musicales.** La licence gratuite de Mixkit autorise l'usage commercial sur le web, les réseaux sociaux et la publicité en ligne, sans crédit. Elle ne couvre ni la télévision, ni la radio, ni les jeux. Lisez vous-même la [licence Mixkit](https://mixkit.co/license/) une fois avant de livrer un travail à un client. Pour la télévision ou la diffusion, utilisez une musique sous licence en mode « Perso ».

### Mode rapide
Rendu sans flou de mouvement, plusieurs fois plus rapide. Le flou de mouvement multiplie le temps de rendu par 3 à 8. Gardez le mode rapide pour les brouillons et désactivez-le pour la version finale.

### Créer le film
Au clic, le formulaire mémorise vos réglages (sauf le nom, la description, le site, les photos et le logo), un dossier de film est créé et Claude Code démarre en arrière-plan. Le Mac reste éveillé pendant la création.

## 5. Pendant la création

- Un grand chronomètre et des étapes cochées : Idée → Projet → Animation → Son → Rendu → Contrôle → Terminé. Les étapes peuvent se répéter, par exemple un contrôle suivi d'une correction et d'un nouveau rendu.
- **Journal** (dépliable) : ce que Claude fait en ce moment.
- **Arrêter** met fin à Claude et au rendu. La progression est perdue.
- Si vous fermez la fenêtre pendant une exécution, l'application demande s'il faut arrêter le film.
- Une notification macOS avec un son vous prévient quand le film est prêt.

## 6. Un film terminé

- La vidéo se lit directement dans la fenêtre. Avec plusieurs langues, des onglets au-dessus du lecteur permettent de passer de l'une à l'autre.
- **Ouvrir dans QuickTime** et **Afficher dans le Finder**.
- **Exporter** (le fichier est créé à côté de la vidéo et le Finder l'affiche) :

| Option | Description |
|---|---|
| Audio MP3 | 320 kbit/s, pour téléphone et messageries |
| Audio WAV | sans perte, pour le montage |
| MP4 pour messageries | fichier plus léger, jusqu'à 1280 px (Telegram, WhatsApp) |
| WebM pour le web | VP9 + Opus, format léger pour les pages web |

**Le format principal** est le MP4 : vidéo H.264 + audio AAC 48 kHz stéréo. Il se lit sur les téléphones, dans les messageries, sur les réseaux sociaux, YouTube et les sites web. Le volume est d'environ −16 LUFS, un niveau normal pour le web.

## 7. Où sont les fichiers

Chaque film a son propre dossier `~/Movies/Cinetic/<date>-<nom>/` :

| Fichier | Description |
|---|---|
| `<nom>.mp4` / `<nom>-<langue>.mp4` | les films terminés |
| `brief.txt` | le brief exact reçu par Claude |
| `meta.json` | les réglages du formulaire et le statut |
| `run.log` | le journal complet de la session Claude Code |
| `thumb.jpg` | la miniature de la galerie |
| `assets/` | les copies de vos photos et de votre logo |
| `music-own.*` | une copie de votre morceau |
| `film/` | le projet Remotion : le code du film, `BEATS.md` (scénario), `CREDITS.md` (crédits musique et images), `out/` (rendus) |

`film/node_modules` occupe ~1 Go. Quand un film vous convient, vous pouvez supprimer ce dossier. Pour refaire un rendu plus tard, exécutez `npm install` dans le dossier `film`.

Les réglages de l'application se trouvent dans `~/Movies/Cinetic/.settings.json` ; le journal d'erreurs de l'application elle-même dans `~/Movies/Cinetic/.app.log`.

## 8. Sécurité et compte

- L'application lance Claude Code en mode headless (`claude -p`) avec la modification de fichiers autorisée et cette liste d'outils : Bash, Read, Write, Edit, Glob, Grep, Skill, Task, WebFetch, TodoWrite. Personne n'est là pour valider les étapes, donc **les commandes s'exécutent sans confirmation**, comme si vous cliquiez sur « Autoriser » à chaque fois. Claude travaille dans le dossier du film et dans le skill, mais il peut techniquement exécuter n'importe quelle commande.
- L'application et ce dépôt ne contiennent aucun identifiant. Chaque utilisateur se connecte à **son propre** Claude Code, et l'utilisation est facturée sur son compte.
- Les scripts du skill ne vont en ligne que pour des logos sous licence ouverte (Simple Icons, svgl, Wikimedia Commons) et pour les sons et musiques Mixkit. Le [rapport Snyk](https://skills.sh/Leonxlnx/cinetic) classe la bibliothèque de sons comme risque faible.

## 9. Questions fréquentes

- **Pas de son.** Via TeamViewer ou un autre accès à distance, le son du Mac n'est généralement pas transmis. Exportez en MP3 ou MP4, envoyez-le-vous et écoutez sur le téléphone.
- **Bandeau « Composants manquants » :** Claude Code, le skill cinetic, `~/.venvs/cinetic` ou ffmpeg manque. `./scripts/check.sh` indique quoi ; relancez ensuite `./scripts/install.sh`.
- **Un film a échoué :** ouvrez son dossier et lisez `run.log` ; on y voit où Claude s'est arrêté.
- **Très lent :** c'est normal sur les Mac Intel. Utilisez le mode rapide et des films courts pour les brouillons. Les Mac Apple Silicon font le rendu bien plus vite.
- **Plus de place :** supprimez `film/node_modules` dans les anciens films.

## 10. Licences et crédits

Le code de l'application est sous licence MIT. Chaque composant tiers (le skill cinetic, Remotion, Claude Code, ffmpeg, pywebview, Mixkit, les bibliothèques Python) a sa propre licence ; ils sont listés avec leurs liens dans [CREDITS.md](../CREDITS.md).
