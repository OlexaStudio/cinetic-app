# Cinetic — Benutzerhandbuch

**Sprachen:** [Українська](manual.uk.md) · [English](manual.en.md) · [Deutsch](manual.de.md) · [Français](manual.fr.md) · [Italiano](manual.it.md) · [Español](manual.es.md)

Cinetic ist eine macOS-App, die kurze Promo-Filme aus Code erstellt. Du füllst ein Formular aus und klickst auf „Film erstellen“. Danach arbeitet Claude Code mit dem Skill [cinetic](https://github.com/Leonxlnx/cinetic) im Hintergrund: Es entwickelt die Idee, animiert, vertont und rendert das fertige Video. Ein Terminal ist nicht nötig.

---

## 1. Voraussetzungen

| Was | Wofür |
|---|---|
| macOS 13 Ventura oder neuer (Apple Silicon oder Intel) | von Claude Code vorausgesetzt |
| Ein kostenpflichtiger Claude-Plan: Pro, Max, Ultra, Team, Enterprise oder ein Console-Konto mit API-Schlüssel | der kostenlose Plan enthält Claude Code nicht; die Nutzung läuft über dein Konto |
| [Claude Code](https://code.claude.com/docs) | erstellt den Film |
| Node.js 22+ | der Skill cinetic und [Remotion](https://www.remotion.dev) |
| Python 3.11+ | das App-Fenster und die Audio-Skripte des Skills |
| ffmpeg 6+ | Rendern, Vorschaubilder, Export |
| ~3 GB für die Installation + ~1–1,5 GB pro Film | jeder Film bekommt ein eigenes Remotion-Projekt mit Paketen (`node_modules`) |
| Internet | Claude, Pakete, Musik und Logos |

Ein Film dauert etwa **1–2 Stunden** und verbraucht viel von deinem Claude-Kontingent. Nach Messungen des Skill-Autors dauerte ein Lauf im Schnitt ~95 Minuten und verbrauchte ~626.000 Tokens.

## 2. Installation — Schritt für Schritt

### Fertige App (empfohlen, ohne Terminal)

1. Lade `Cinetic-<Version>.dmg` von der Seite [Releases](https://github.com/OlexaStudio/cinetic-app/releases/latest), öffne es und zieh **Cinetic** im selben Fenster auf den Ordner **Applications**.
2. Öffne Cinetic aus „Programme“. macOS meldet, dass es die App **„nicht überprüfen“** konnte: Sie ist kostenlos und nicht mit einer bezahlten Apple Developer ID signiert. Das ist normal; du erlaubst sie **einmal**:
   - **macOS 15 Sequoia und neuer:** „Fertig“ → **Systemeinstellungen → Datenschutz & Sicherheit** → nach unten zu „Sicherheit“ → **„Dennoch öffnen“** → Passwort oder Touch ID → noch einmal **„Dennoch öffnen“**;
   - **macOS 13–14:** in „Programme“ Cinetic mit ctrl-Taste (oder rechts) anklicken → **„Öffnen“** → **„Öffnen“**.

   Meldet macOS, die App sei „beschädigt“, oder fehlt der Knopf, führe einmal im Terminal `/usr/bin/xattr -dr com.apple.quarantine /Applications/Cinetic.app` aus.
3. **Erster Start.** Cinetic prüft, was fehlt, und bietet an, es zu installieren: Python und Pakete, Node.js 22, ffmpeg, Claude Code und den Skill cinetic. Alles landet in deinem Benutzerordner (`~/.local`, `~/.venvs/cinetic`, `~/.claude/skills`), ohne Administratorpasswort und ohne Terminal: etwa 1,5 GB und 10–20 Minuten. Zu jedem Schritt kommt eine Mitteilung, das Protokoll liegt in `~/Movies/Cinetic/.setup.log`. Was schon da ist (etwa dein Claude Code), wird nicht neu installiert.
4. Dann öffnet sich der Browser: Melde dich mit einem Claude-Konto mit **bezahltem Tarif** an (Pro, Max oder höher) oder wähle Console, wenn du einen API-Schlüssel hast. Mit dem kostenlosen Tarif funktioniert Cinetic nicht.

**Aktualisieren:** das neue DMG laden und Cinetic erneut nach Applications ziehen, das alte ersetzen. **Deinstallieren:** Cinetic in den Papierkorb ziehen; die Komponenten liegen in `~/.venvs/cinetic`, `~/.local/share/cinetic`, `~/.local/bin` und `~/.claude/skills/cinetic*`.

### Über das Terminal (für Entwickler)

Alles zusammen dauert 20–40 Minuten; auf Intel-Macs wegen ffmpeg eventuell länger (siehe Schritt 4). Das Terminal brauchst du nur für die Installation; danach ist Cinetic eine ganz normale App.

### Schritt 0. Deinen Mac kennen

Apple-Menü  → **Über diesen Mac**.
- **macOS** muss Version 13 oder neuer sein.
- **Chip:** „Apple M1/M2/M3/M4…“ bedeutet Apple Silicon, „Intel“ bedeutet Intel. Einige Schritte unten hängen davon ab.

### Schritt 1. Terminal öffnen

Drücke ⌘ Leertaste, tippe **Terminal** und drücke Enter.

So führst du die Befehle in diesem Handbuch aus: Zeile kopieren, ins Terminal einfügen (⌘ V) und Enter drücken. Fragt das Terminal nach einem Passwort, ist es das Passwort deines Macs; beim Tippen erscheint nichts, das ist normal.

### Schritt 2. Apple-Entwicklerwerkzeuge (git und Compiler)

```bash
xcode-select --install
```
Ein Fenster erscheint: Klicke auf **Installieren** und warte 5–15 Minuten. Meldet das Terminal `already installed`, ist dieser Schritt erledigt.

Prüfen: `git --version` zeigt eine Version wie `git version 2.50.1`.

### Schritt 3. Homebrew (Paketmanager)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```
Das Skript fragt nach deinem Passwort und nach Enter. Am Ende zeigt es einen Block **Next steps**.

**Nur Apple Silicon:** Führe die beiden Befehle aus diesem Block aus, damit das Terminal `brew` findet:
```bash
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv)"
```

Prüfen: `brew --version`.

### Schritt 4. Node.js, Python und ffmpeg

```bash
brew install node python@3.12 ffmpeg
```

Prüfen:
```bash
node -v                 # v22 oder neuer
python3.12 --version    # Python 3.12.x
ffmpeg -version | head -1
```

**Intel-Mac und ffmpeg.** Auf Intel baut Homebrew die Abhängigkeiten von ffmpeg oft aus dem Quellcode, das kann Stunden dauern. Hängt `brew install` lange bei `Building…`, drücke Ctrl+C und dann:
- ohne ffmpeg installieren: `brew install node python@3.12`;
- wenn der Mac schon ein ffmpeg 6+ hat (z. B. in Jellyfin), einfach verlinken:
  ```bash
  ln -s /Applications/Jellyfin.app/Contents/MacOS/ffmpeg /usr/local/bin/ffmpeg
  ln -s /Applications/Jellyfin.app/Contents/MacOS/ffprobe /usr/local/bin/ffprobe
  ```
- oder `brew install ffmpeg` über Nacht laufen lassen.

### Schritt 5. Claude Code

Der offizielle Installer (aktualisiert sich selbst):
```bash
curl -fsSL https://claude.ai/install.sh | bash
```
Während des Downloads zeigt er nichts an, das ist normal. Danach **öffne ein neues Terminal-Fenster** (⌘ N) und prüfe:
```bash
claude --version
```

Erscheint `command not found: claude`, füge den Installationsordner zum PATH hinzu und prüfe erneut:
```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
```

**Anmelden:** Führe `claude` aus; im Browser öffnet sich eine Anmeldeseite. Melde dich mit deinem kostenpflichtigen Claude-Konto an, geh zurück ins Terminal und tippe `/exit`.

Ausführliche Prüfung: `claude doctor`.

### Schritt 6. Cinetic herunterladen

**Variante A — mit git (empfohlen, am einfachsten zu aktualisieren):**
```bash
git clone https://github.com/OlexaStudio/cinetic-app.git ~/cinetic-app
```

**Variante B — als ZIP:** Klicke auf der Repository-Seite auf **Code → Download ZIP**, entpacke das Archiv, benenne den Ordner in `cinetic-app` um und verschiebe ihn in deinen Benutzerordner. Entferne dann die Markierung „aus dem Internet geladen“:
```bash
xattr -dr com.apple.quarantine ~/cinetic-app
```

### Schritt 7. Installer starten

```bash
cd ~/cinetic-app
./scripts/install.sh
```

Die mit ▸ markierten Zeilen zeigen, was gerade passiert:
1. Prüfung von macOS 13+, Claude Code, Node 22+ und Python 3.11+;
2. ffmpeg (wird über Homebrew installiert, falls es fehlt);
3. Installation des Skills cinetic: `npx skills add Leonxlnx/cinetic -g -a claude-code -y`. Der Skill-Installer kann eine Sicherheitsübersicht mit **MEDIUM** anzeigen. Das betrifft die Soundbibliothek, die der Skill aus dem Internet lädt; Snyk bewertet das tatsächliche Risiko als gering (0,10);
4. die Python-Umgebung `~/.venvs/cinetic` und ihre Pakete (einige hundert MB, 5–15 Minuten);
5. Kopieren von `Cinetic.app` nach `~/Applications`.

Erscheint `permission denied`, führe `chmod +x scripts/*.sh` aus und starte erneut.

### Schritt 8. Prüfen, ob alles da ist

```bash
./scripts/check.sh
```
Jede Zeile sollte ein grünes ✓ haben, und die letzte Zeile lautet **All set**. Zu jedem roten ✖ steht der Befehl, der es behebt.

### Schritt 9. Erster Start

1. ⌘ Leertaste → **Cinetic** → Enter. Damit die App griffbereit ist, zieh ihr Symbol in den festen Teil des Docks.
2. Blockiert macOS den Start: **Systemeinstellungen → Datenschutz & Sicherheit → „Dennoch öffnen“**, oder führe aus:
   `xattr -dr com.apple.quarantine ~/Applications/Cinetic.app`
3. **Erster Testfilm:** 10 s, Schnellmodus, eine Zeile Beschreibung. In 30–60 Minuten weißt du, dass die ganze Kette funktioniert.

### Aktualisieren

```bash
cd ~/cinetic-app && git pull && ./scripts/install.sh
```
Deine Filme und Einstellungen in `~/Movies/Cinetic` bleiben unberührt. Der Skill cinetic wird mit demselben Befehl `npx skills add …` aktualisiert (den `install.sh` ausführt). Claude Code aus dem offiziellen Installer aktualisiert sich selbst.

### Deinstallieren

```bash
rm -rf ~/Applications/Cinetic.app ~/.venvs/cinetic ~/cinetic-app
rm -rf ~/.claude/skills/cinetic ~/.claude/skills/cinetic-studio
```
Lösche den Filmordner `~/Movies/Cinetic` nur, wenn du die Videos nicht mehr brauchst. Die Homebrew-Pakete (`node`, `python@3.12`, `ffmpeg`) können bleiben oder mit `brew uninstall` entfernt werden.

### Manuelle Installation (ohne Skript)

Wenn du jeden Schritt sehen willst — genau das macht `install.sh`:
```bash
npx -y skills add Leonxlnx/cinetic -g -a claude-code -y
python3.12 -m venv ~/.venvs/cinetic
~/.venvs/cinetic/bin/pip install --upgrade pip
~/.venvs/cinetic/bin/pip install -r ~/cinetic-app/requirements.txt
mkdir -p ~/Applications ~/Movies/Cinetic
cp -R ~/cinetic-app/app/Cinetic.app ~/Applications/
```

### Wenn etwas schiefgeht

| Was du siehst | Was zu tun ist |
|---|---|
| `zsh: command not found: brew` | auf Apple Silicon die beiden `shellenv`-Befehle aus Schritt 3 ausführen |
| `Node 18 found; the cinetic skill needs Node 22+` | `brew upgrade node` |
| `claude: command not found` | der PATH-Befehl aus Schritt 5, dann ein neues Terminal-Fenster |
| der Installer meldet „Claude Code not found“, obwohl es installiert ist | neues Terminal-Fenster öffnen oder den Pfad setzen: `export CINETIC_CLAUDE=/pfad/zu/claude` |
| `Could not build wheels for llvmlite` (Intel) | die Pakete wurden nicht aus der `requirements.txt` des Repositorys installiert, die Intel-taugliche Versionen festlegt; `install.sh` erneut ausführen |
| `brew install ffmpeg` baut stundenlang (Intel) | Ctrl+C und ein fertiges ffmpeg verlinken (Schritt 4) |
| die App öffnet sich nicht oder schließt sofort | `~/Movies/Cinetic/.app.log` lesen; `~/.venvs/cinetic/bin/python -c "import webview"` prüfen |
| ein Banner „Fehlende Komponenten“ im Fenster | `./scripts/check.sh` zeigt, was fehlt |
| „App ist beschädigt“ / „nicht verifizierter Entwickler“ | der `xattr`-Befehl aus Schritt 9 |

## 3. Das Fenster

- **Linke Leiste:** „Neuer Film“, die Galerie „Meine Filme“ mit Vorschaubildern und Status (grüner Punkt: fertig, pulsierend orange: läuft, rot: Fehler), „Ordner öffnen“.
- **Oben rechts:** Theme-Schalter (☀️ hell, 🌙 dunkel, 🖥 System) und Sprache der Oberfläche (UA, EN, DE, FR, IT, ES). Beide Einstellungen werden gespeichert; das Theme schaltet auch den macOS-Fensterrahmen um.

## 4. Einen Film erstellen

### Was wir bewerben und Beschreibung
Name von Produkt, Website oder Marke (Pflicht) und eine kurze Beschreibung: was es ist, für wen, die Kernbotschaft, 2–3 Vorteile. **Die Beschreibung darf in jeder Sprache sein.** Die Sprache der Texte im Film wird separat gewählt (siehe unten).

### Fotos & Logo (optional)
- **Logo:** eine PNG-, SVG- oder JPG-Datei. Claude verwendet es als Markenzeichen und zeichnet es nie neu.
- **Fotos:** bis zu 30 Dateien (JPG, PNG, WebP, HEIC vom iPhone). Vorschaubilder erscheinen im Formular; mit × entfernst du eines.
- HEIC wird beim Start automatisch in JPG umgewandelt.
- Ein gelbes „!“ bedeutet: Das Foto ist kleiner als 1280 px und kann im Film unscharf wirken.
- Claude baut den Film um deine Fotos herum und ersetzt sie nie durch Stockmaterial. Alle Fotos bekommen einen einheitlichen Look und werden in Szene gesetzt: langsame Fahrten, Masken, ein „Entwickeln“-Effekt, Vorher/Nachher-Vergleiche. Ein Foto fällt nur weg, wenn es in der gezeigten Größe unscharf ist; Claude nennt jedes weggelassene Foto.
- **Tipp:** Helle, scharfe Fotos ab 1920 px mit einem klaren Motiv funktionieren am besten. 5–10 gute Fotos sind besser als 30 gemischte.

### Filmtyp
| Typ | Wofür |
|---|---|
| Launch-Teaser | Spannung und Kernidee |
| Feature-Loop | zeigt eine Funktion |
| Logo-Sting | kurze Logo-Animation (Länge wird auf 6 s gesetzt) |
| Social vertikal | vertikaler Film (Format wechselt auf 9:16) |

### Format und Länge
- **Formate:** 16:9 (YouTube, Website, 1920×1080), 9:16 (Reels, TikTok, Shorts, 1080×1920), 1:1 (Feed, 1080×1080).
- **Länge:** 6, 10, 15, 20, 25 oder 30 s. Längere Filme brauchen entsprechend länger zum Rendern.

### Sprachen der Texte im Film
- Wähle eine oder mehrere: English, Українська, Deutsch, Français, Italiano, Español, עברית. Eine Zahl neben jeder gewählten Sprache zeigt die Reihenfolge; **die erste ist die Hauptsprache**.
- Der Film wird einmal in der Hauptsprache gebaut. Jede weitere Sprache wird als eigene Datei mit derselben Animation und übersetztem Text gerendert. Markennamen bleiben unübersetzt; Hebräisch läuft von rechts nach links.
- Jede weitere Sprache ist ein weiterer Rendervorgang, etwa +10–20 Minuten.
- Die Dateien heißen `name-uk.mp4`, `name-en.mp4` usw. Bei nur einer Sprache heißt die Datei einfach `name.mp4`.

### Marke, Farben, Website
- **Marke:** freier Text zu Stil, Schrift und Stimmung. Er hat Vorrang vor dem Standardstil.
- **Markenfarben:** Akzent und Hintergrund, mit der Pipette gewählt.
- **Website:** ein Link, den Claude für den Stil der Marke studiert.

### Ton und Musik
- **Ton:** Effekte synchron zur Bewegung. Aus bedeutet einen stummen Film.
- **Musik → Auto:** Claude wählt aus der eingebauten Bibliothek des Skills: 39 Tracks mit gemessenem Tempo und Beats (31 von Mixkit, 8 unter CC BY) plus Mixkit-Soundeffekte. Tracks ohne Namensnennungspflicht werden bevorzugt; eine nötige Nennung landet in `film/CREDITS.md`.
- **Musik → Eigene:** Wähle deinen eigenen Track (MP3, WAV, M4A, AAC, AIFF, FLAC). Seine Länge wird daneben angezeigt.
  - **So wird der Ausschnitt gewählt:** Das Skript des Skills misst Tempo (BPM) und Beats und sucht dann einen Startpunkt, an dem der Hauptmoment des Films auf einen Anstieg der Musik fällt. Schnitte und Bewegungen liegen auf dem Beat. Am Ende läuft nur Musik: Sie blendet aus oder bricht ab, und die letzten 0,5–1 s sind still.
  - **Feld „Start bei“:** leer — Claude wählt den Start. `1:05` oder `65` — der Track beginnt genau dort.
  - **Länge:** Der Track muss länger als der Film sein, mindestens 10–15 s. Du musst ihn nicht auf die Filmlänge kürzen; der Rest wird abgeschnitten. Reicht die Musik ab dem gewählten Punkt nicht, startet die App nicht und zeigt einen Hinweis.

**Musiklizenzen.** Die kostenlose Mixkit-Lizenz erlaubt kommerzielle Nutzung im Web, in sozialen Medien und in Online-Werbung ohne Namensnennung. Sie deckt weder TV noch Radio oder Spiele ab. Lies die [Mixkit-Lizenz](https://mixkit.co/license/) einmal selbst, bevor du Arbeit an einen Kunden lieferst. Für TV oder Rundfunk nutze lizenzierte Musik im Modus „Eigene“.

### Schnellmodus
Rendert ohne Bewegungsunschärfe, um ein Vielfaches schneller. Bewegungsunschärfe vervielfacht die Renderzeit um das 3–8-Fache. Für Entwürfe eingeschaltet lassen, für die finale Version ausschalten.

### Film erstellen
Beim Klick merkt sich das Formular deine Einstellungen (außer Name, Beschreibung, Website, Fotos und Logo), ein Filmordner wird angelegt und Claude Code startet im Hintergrund. Während der Film entsteht, bleibt der Mac wach.

## 5. Während der Film entsteht

- Ein großer Timer und abgehakte Etappen: Idee → Projekt → Animation → Ton → Rendern → Prüfung → Fertig. Etappen können sich wiederholen, z. B. Prüfung, Korrektur und erneutes Rendern.
- **Protokoll** (aufklappbar): was Claude gerade tut.
- **Stoppen** beendet Claude und das Rendern. Der Fortschritt geht verloren.
- Wird das Fenster während eines Laufs geschlossen, fragt die App, ob der Film gestoppt werden soll.
- Eine macOS-Mitteilung mit Ton meldet, wenn der Film fertig ist.

## 6. Ein fertiger Film

- Das Video läuft direkt im Fenster. Bei mehreren Sprachen wechseln Tabs über dem Player zwischen ihnen.
- **In QuickTime öffnen** und **Im Finder zeigen**.
- **Export** (die Datei landet neben dem Video, und der Finder zeigt sie an):

| Option | Was es ist |
|---|---|
| Audio MP3 | 320 kbit/s, für Handy und Messenger |
| Audio WAV | verlustfrei, für den Schnitt |
| MP4 für Messenger | kleinere Datei, bis 1280 px (Telegram, WhatsApp) |
| WebM für Websites | VP9 + Opus, leichtes Format für Webseiten |

**Das Hauptformat** ist MP4: H.264-Video + AAC-Audio 48 kHz Stereo. Es läuft auf Handys, in Messengern, sozialen Medien, YouTube und auf Websites. Die Lautheit liegt bei etwa −16 LUFS, ein normaler Wert fürs Web.

## 7. Wo die Dateien liegen

Jeder Film hat einen eigenen Ordner `~/Movies/Cinetic/<datum>-<name>/`:

| Datei | Was es ist |
|---|---|
| `<name>.mp4` / `<name>-<sprache>.mp4` | die fertigen Filme |
| `brief.txt` | der genaue Auftrag, den Claude bekam |
| `meta.json` | die Formulareinstellungen und der Status |
| `run.log` | das vollständige Protokoll der Claude-Code-Sitzung |
| `thumb.jpg` | das Vorschaubild für die Galerie |
| `assets/` | Kopien deiner Fotos und deines Logos |
| `music-own.*` | eine Kopie deines Tracks |
| `film/` | das Remotion-Projekt: der Code des Films, `BEATS.md` (Drehbuch), `CREDITS.md` (Nachweise für Musik und Bilder), `out/` (Renderings) |

`film/node_modules` belegt ~1 GB. Wenn du mit einem Film zufrieden bist, kannst du diesen Ordner löschen. Für ein späteres Neu-Rendern führe `npm install` im Ordner `film` aus.

Die Einstellungen der App liegen in `~/Movies/Cinetic/.settings.json`; das Fehlerprotokoll der App selbst in `~/Movies/Cinetic/.app.log`.

## 8. Sicherheit und dein Konto

- Die App startet Claude Code im Headless-Modus (`claude -p`) mit erlaubter Dateibearbeitung und dieser Werkzeugliste: Bash, Read, Write, Edit, Glob, Grep, Skill, Task, WebFetch, TodoWrite. Niemand kann Schritte bestätigen, daher **laufen Befehle ohne Rückfrage**, als würdest du jedes Mal „Erlauben“ klicken. Claude arbeitet im Filmordner und im Skill, kann technisch aber jeden Befehl ausführen.
- Die App und dieses Repository enthalten keine Zugangsdaten. Jeder Nutzer meldet sich bei **seinem eigenen** Claude Code an, und die Nutzung läuft über sein Konto.
- Die Skripte des Skills gehen nur online für offen lizenzierte Logos (Simple Icons, svgl, Wikimedia Commons) sowie für Mixkit-Sounds und -Musik. Der [Snyk-Bericht](https://skills.sh/Leonxlnx/cinetic) stuft die Soundbibliothek als geringes Risiko ein.

## 9. Häufige Fragen

- **Kein Ton.** Über TeamViewer oder anderen Fernzugriff wird der Ton des Macs meist nicht übertragen. Exportiere MP3 oder MP4, schick sie dir selbst und hör auf dem Handy.
- **Banner „Fehlende Komponenten“:** Claude Code, der Skill cinetic, `~/.venvs/cinetic` oder ffmpeg fehlt. `./scripts/check.sh` zeigt was; dann `./scripts/install.sh` erneut ausführen.
- **Ein Film ist fehlgeschlagen:** Öffne seinen Ordner und lies `run.log`; dort steht, wo Claude aufgehört hat.
- **Sehr langsam:** normal auf Intel-Macs. Für Entwürfe Schnellmodus und kurze Filme. Macs mit Apple Silicon rendern um ein Vielfaches schneller.
- **Speicher wird knapp:** `film/node_modules` in alten Filmen löschen.

## 10. Lizenzen und Nachweise

Der Code der App steht unter der MIT-Lizenz. Alle Fremdkomponenten (der Skill cinetic, Remotion, Claude Code, ffmpeg, pywebview, Mixkit, die Python-Bibliotheken) haben eigene Lizenzen; sie sind mit Links in [CREDITS.md](../CREDITS.md) aufgeführt.
