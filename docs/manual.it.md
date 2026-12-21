# Cinetic — manuale d'uso

**Lingue:** [Українська](manual.uk.md) · [English](manual.en.md) · [Deutsch](manual.de.md) · [Français](manual.fr.md) · [Italiano](manual.it.md) · [Español](manual.es.md)

Cinetic è un'app per macOS che crea brevi video promo partendo dal codice. Compili un modulo e premi «Crea video». A quel punto Claude Code, con lo skill [cinetic](https://github.com/Leonxlnx/cinetic), lavora in background: trova l'idea, anima, aggiunge l'audio e renderizza il video finito. Il terminale non serve.

---

## 1. Requisiti

| Cosa | A cosa serve |
|---|---|
| macOS 13 Ventura o successivo (Apple Silicon o Intel) | richiesto da Claude Code |
| Un piano Claude a pagamento: Pro, Max, Ultra, Team, Enterprise, oppure un account Console con chiave API | il piano gratuito non include Claude Code; l'uso viene addebitato sul tuo account |
| [Claude Code](https://code.claude.com/docs) | è lui a creare il video |
| Node.js 22+ | lo skill cinetic e [Remotion](https://www.remotion.dev) |
| Python 3.11+ | la finestra dell'app e gli script audio dello skill |
| ffmpeg 6+ | rendering, miniature, esportazione |
| ~3 GB per l'installazione + ~1–1,5 GB per ogni video | ogni video ha il suo progetto Remotion con i pacchetti (`node_modules`) |
| Internet | Claude, pacchetti, musica e loghi |

Un video richiede circa **1–2 ore** e consuma buona parte dei limiti di Claude. Secondo le misurazioni dell'autore dello skill, un'esecuzione dura in media ~95 minuti e usa ~626.000 token.

## 2. Installazione passo per passo

### App pronta (consigliato, senza Terminale)

1. Scarica `Cinetic-<versione>.dmg` dalla pagina [Releases](https://github.com/OlexaStudio/cinetic-app/releases/latest), aprilo e trascina **Cinetic** sulla cartella **Applications** nella stessa finestra.
2. Apri Cinetic da Applicazioni. macOS dice che **«non è stato possibile verificare»** l’app: è gratuita e non è firmata con un Apple Developer ID a pagamento. È normale; basta consentirla **una volta**:
   - **macOS 15 Sequoia e successivi:** «Fine» → **Impostazioni di Sistema → Privacy e sicurezza** → scorri fino a «Sicurezza» → **«Apri comunque»** → password o Touch ID → di nuovo **«Apri comunque»**;
   - **macOS 13–14:** in Applicazioni, Ctrl-clic (o clic destro) su Cinetic → **Apri** → **Apri**.

   Se macOS dice che l’app «è danneggiata», o il pulsante non c’è, esegui una volta nel Terminale `/usr/bin/xattr -dr com.apple.quarantine /Applications/Cinetic.app`.
3. **Primo avvio.** Cinetic controlla cosa manca e propone di installarlo: Python e pacchetti, Node.js 22, ffmpeg, Claude Code e lo skill cinetic. Tutto va nella tua cartella Inizio (`~/.local`, `~/.venvs/cinetic`, `~/.claude/skills`), senza password di amministratore e senza Terminale: circa 1,5 GB e 10–20 minuti. Per ogni passaggio arriva una notifica; il registro è in `~/Movies/Cinetic/.setup.log`. Ciò che c’è già (ad esempio il tuo Claude Code) non viene reinstallato.
4. Poi si apre il browser: accedi con un account Claude con un **piano a pagamento** (Pro, Max o superiore), oppure scegli Console se hai una chiave API. Con il piano gratuito Cinetic non funziona.

**Aggiornamento:** scarica il nuovo DMG e trascina Cinetic in Applications sostituendo quello vecchio. **Disinstallazione:** trascina Cinetic nel Cestino; i componenti sono in `~/.venvs/cinetic`, `~/.local/share/cinetic`, `~/.local/bin` e `~/.claude/skills/cinetic*`.

### Dal Terminale (per sviluppatori)

Il tutto richiede 20–40 minuti; sui Mac Intel può volerci di più a causa di ffmpeg (vedi il passo 4). Il Terminale serve solo per l'installazione; dopo, Cinetic è un'app come le altre.

### Passo 0. Conosci il tuo Mac

Menu  → **Informazioni su questo Mac**.
- **macOS** deve essere la versione 13 o successiva.
- **Chip:** «Apple M1/M2/M3/M4…» significa Apple Silicon, «Intel» significa Intel. Alcuni passi qui sotto dipendono da questo.

### Passo 1. Apri il Terminale

Premi ⌘ Spazio, digita **Terminale** (o Terminal) e premi Invio.

Come eseguire i comandi di questo manuale: copia una riga, incollala nel Terminale (⌘ V) e premi Invio. Se il Terminale chiede una password, è quella del tuo Mac; mentre digiti non appare nulla, è normale.

### Passo 2. Strumenti per sviluppatori Apple (git e compilatori)

```bash
xcode-select --install
```
Compare una finestra: fai clic su **Installa** e attendi 5–15 minuti. Se il Terminale risponde `already installed`, il passo è già fatto.

Verifica: `git --version` mostra una versione, ad esempio `git version 2.50.1`.

### Passo 3. Homebrew (gestore di pacchetti)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```
Lo script chiede la password e di premere Invio. Alla fine mostra un blocco **Next steps**.

**Solo Apple Silicon:** esegui i due comandi di quel blocco, così il Terminale trova `brew`:
```bash
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv)"
```

Verifica: `brew --version`.

### Passo 4. Node.js, Python e ffmpeg

```bash
brew install node python@3.12 ffmpeg
```

Verifica:
```bash
node -v                 # v22 o successiva
python3.12 --version    # Python 3.12.x
ffmpeg -version | head -1
```

**Mac Intel e ffmpeg.** Su Intel, Homebrew spesso compila dai sorgenti le dipendenze di ffmpeg, e può volerci qualche ora. Se `brew install` resta a lungo su `Building…`, premi Ctrl+C e poi:
- installa senza ffmpeg: `brew install node python@3.12`;
- se il Mac ha già un ffmpeg 6+ (ad esempio dentro Jellyfin), crea semplicemente un collegamento:
  ```bash
  ln -s /Applications/Jellyfin.app/Contents/MacOS/ffmpeg /usr/local/bin/ffmpeg
  ln -s /Applications/Jellyfin.app/Contents/MacOS/ffprobe /usr/local/bin/ffprobe
  ```
- oppure lascia lavorare `brew install ffmpeg` durante la notte.

### Passo 5. Claude Code

L'installer ufficiale (si aggiorna da solo):
```bash
curl -fsSL https://claude.ai/install.sh | bash
```
Durante il download non mostra nulla, è normale. Quando ha finito, **apri una nuova finestra del Terminale** (⌘ N) e verifica:
```bash
claude --version
```

Se vedi `command not found: claude`, aggiungi la cartella di installazione al PATH e verifica di nuovo:
```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
```

**Accesso:** esegui `claude`; nel browser si apre una pagina di accesso. Entra con il tuo account Claude a pagamento, torna al Terminale e digita `/exit`.

Verifica dettagliata: `claude doctor`.

### Passo 6. Scarica Cinetic

**Opzione A — con git (consigliata, aggiornamenti più semplici):**
```bash
git clone https://github.com/OlexaStudio/cinetic-app.git ~/cinetic-app
```

**Opzione B — come ZIP:** nella pagina del repository fai clic su **Code → Download ZIP**, estrai l'archivio, rinomina la cartella in `cinetic-app` e spostala nella tua cartella Inizio. Poi togli il contrassegno «scaricato da Internet»:
```bash
xattr -dr com.apple.quarantine ~/cinetic-app
```

### Passo 7. Avvia l'installer

```bash
cd ~/cinetic-app
./scripts/install.sh
```

Le righe con ▸ mostrano cosa sta succedendo:
1. verifica di macOS 13+, Claude Code, Node 22+ e Python 3.11+;
2. ffmpeg (installato con Homebrew se manca);
3. installazione dello skill cinetic: `npx skills add Leonxlnx/cinetic -g -a claude-code -y`. L'installer degli skill può mostrare un riepilogo di sicurezza con **MEDIUM**. Riguarda la libreria di suoni che lo skill scarica; Snyk valuta il rischio reale come basso (0,10);
4. l'ambiente Python `~/.venvs/cinetic` e i suoi pacchetti (qualche centinaio di MB, 5–15 minuti);
5. la copia di `Cinetic.app` in `~/Applications`.

Se vedi `permission denied`, esegui `chmod +x scripts/*.sh` e riprova.

### Passo 8. Verifica che sia tutto a posto

```bash
./scripts/check.sh
```
Ogni riga deve avere un ✓ verde e l'ultima deve dire **All set**. Accanto a ogni ✖ rosso c'è il comando che risolve il problema.

### Passo 9. Primo avvio

1. ⌘ Spazio → **Cinetic** → Invio. Per averla sempre a portata di mano, trascina la sua icona nella parte fissa del Dock.
2. Se macOS ne blocca l'apertura: **Impostazioni di Sistema → Privacy e sicurezza → «Apri comunque»**, oppure esegui:
   `xattr -dr com.apple.quarantine ~/Applications/Cinetic.app`
3. **Primo video di prova:** 10 s, modalità veloce, una riga di descrizione. In 30–60 minuti saprai che l'intera catena funziona.

### Aggiornare

```bash
cd ~/cinetic-app && git pull && ./scripts/install.sh
```
I tuoi video e le impostazioni in `~/Movies/Cinetic` non vengono toccati. Lo skill cinetic si aggiorna con lo stesso comando `npx skills add …` (eseguito da `install.sh`). Claude Code installato con l'installer ufficiale si aggiorna da solo.

### Disinstallare

```bash
rm -rf ~/Applications/Cinetic.app ~/.venvs/cinetic ~/cinetic-app
rm -rf ~/.claude/skills/cinetic ~/.claude/skills/cinetic-studio
```
Elimina la cartella dei video `~/Movies/Cinetic` solo se i video non ti servono più. I pacchetti Homebrew (`node`, `python@3.12`, `ffmpeg`) possono restare o essere rimossi con `brew uninstall`.

### Installazione manuale (senza lo script)

Se vuoi vedere ogni passo, ecco esattamente cosa fa `install.sh`:
```bash
npx -y skills add Leonxlnx/cinetic -g -a claude-code -y
python3.12 -m venv ~/.venvs/cinetic
~/.venvs/cinetic/bin/pip install --upgrade pip
~/.venvs/cinetic/bin/pip install -r ~/cinetic-app/requirements.txt
mkdir -p ~/Applications ~/Movies/Cinetic
cp -R ~/cinetic-app/app/Cinetic.app ~/Applications/
```

### Se qualcosa va storto

| Cosa vedi | Cosa fare |
|---|---|
| `zsh: command not found: brew` | su Apple Silicon esegui i due comandi `shellenv` del passo 3 |
| `Node 18 found; the cinetic skill needs Node 22+` | `brew upgrade node` |
| `claude: command not found` | il comando PATH del passo 5, poi una nuova finestra del Terminale |
| l'installer dice «Claude Code not found» anche se è installato | apri una nuova finestra del Terminale o indica il percorso: `export CINETIC_CLAUDE=/percorso/di/claude` |
| `Could not build wheels for llvmlite` (Intel) | i pacchetti non sono stati installati dal `requirements.txt` del repository, che fissa versioni compatibili con Intel; riesegui `install.sh` |
| `brew install ffmpeg` compila per ore (Intel) | Ctrl+C e collegamento a un ffmpeg già pronto (passo 4) |
| l'app non si apre o si chiude subito | leggi `~/Movies/Cinetic/.app.log`; verifica `~/.venvs/cinetic/bin/python -c "import webview"` |
| un banner «Componenti mancanti» nella finestra | `./scripts/check.sh` mostra cosa manca |
| «l'app è danneggiata» / «sviluppatore non identificato» | il comando `xattr` del passo 9 |

## 3. La finestra

- **Pannello sinistro:** «Nuovo video», la galleria «I miei video» con miniature e stato (punto verde: fatto, arancione pulsante: in corso, rosso: errore), «Apri cartella».
- **In alto a destra:** il selettore del tema (☀️ chiaro, 🌙 scuro, 🖥 sistema) e la lingua dell'interfaccia (UA, EN, DE, FR, IT, ES). Entrambe le scelte vengono ricordate; il tema cambia anche la cornice della finestra macOS.

## 4. Creare un video

### Cosa promuoviamo e descrizione
Il nome del prodotto, del sito o del brand (obbligatorio) e una breve descrizione: cos'è, per chi, il messaggio chiave, 2–3 vantaggi. **La descrizione può essere in qualsiasi lingua.** La lingua dei testi nel video si sceglie a parte (vedi sotto).

### Foto e logo (facoltativo)
- **Logo:** un file PNG, SVG o JPG. Claude lo usa come marchio e non lo ridisegna mai.
- **Foto:** fino a 30 file (JPG, PNG, WebP, HEIC da iPhone). Le miniature compaiono nel modulo; per rimuoverne una usa la sua ×.
- Gli HEIC vengono convertiti automaticamente in JPG all'avvio.
- Un «!» giallo significa che la foto è sotto i 1280 px e nel video potrebbe risultare sfocata.
- Claude costruisce il video attorno alle tue foto e non le sostituisce mai con immagini di stock. Tutte le foto ricevono un'unica correzione colore e vengono animate: carrellate lente, maschere, un effetto di «sviluppo», confronti prima/dopo. Una foto viene scartata solo se è sfocata alla dimensione in cui verrebbe mostrata, e Claude indica ogni foto scartata.
- **Consiglio:** funzionano meglio foto luminose e nitide da 1920 px in su, con un soggetto chiaro. 5–10 buone foto valgono più di 30 assortite.

### Tipo di video
| Tipo | A cosa serve |
|---|---|
| Teaser di lancio | suspense e idea chiave |
| Loop funzione | mostra una funzione |
| Logo animato | breve animazione del logo (durata impostata a 6 s) |
| Verticale social | video verticale (il formato passa a 9:16) |

### Formato e durata
- **Formati:** 16:9 (YouTube, sito, 1920×1080), 9:16 (Reels, TikTok, Shorts, 1080×1920), 1:1 (feed, 1080×1080).
- **Durata:** 6, 10, 15, 20, 25 o 30 s. I video più lunghi richiedono un rendering proporzionalmente più lungo.

### Lingue dei testi nel video
- Scegline una o più: English, Українська, Deutsch, Français, Italiano, Español, עברית. Un numero accanto a ogni lingua scelta indica l'ordine; **la prima è la lingua principale**.
- Il video viene costruito una volta nella lingua principale. Ogni lingua in più viene renderizzata in un file a parte, con la stessa animazione e il testo tradotto. I nomi dei brand non vengono tradotti; l'ebraico si legge da destra a sinistra.
- Ogni lingua in più è un rendering in più, circa +10–20 minuti.
- I file si chiamano `nome-uk.mp4`, `nome-en.mp4` e così via. Con una sola lingua il file si chiama semplicemente `nome.mp4`.

### Brand, colori, sito
- **Brand:** testo libero su stile, font e atmosfera. Ha la precedenza sullo stile predefinito.
- **Colori del brand:** accento e sfondo, scelti con il contagocce.
- **Sito:** un link che Claude studia per riprendere lo stile del brand.

### Audio e musica
- **Audio:** effetti sincronizzati al movimento. Se disattivato, il video è muto.
- **Musica → Auto:** Claude sceglie dalla libreria integrata dello skill: 39 brani con tempo e battiti misurati (31 da Mixkit, 8 con licenza CC BY) più gli effetti sonori di Mixkit. Si preferiscono i brani che non richiedono crediti; ogni credito necessario finisce in `film/CREDITS.md`.
- **Musica → Propria:** scegli il tuo brano (MP3, WAV, M4A, AAC, AIFF, FLAC). La sua durata appare accanto.
  - **Come si sceglie il frammento:** lo script dello skill misura il tempo (BPM) e i battiti, poi cerca un punto di partenza in cui il momento chiave del video cade su una salita della musica. Tagli e movimenti cadono a tempo. Il finale è solo musica: sfuma o si interrompe, e gli ultimi 0,5–1 s sono in silenzio.
  - **Campo «Inizia da»:** vuoto, sceglie Claude. `1:05` o `65` fa partire il brano esattamente da lì.
  - **Durata:** il brano deve essere più lungo del video, di almeno 10–15 s. Non serve tagliarlo alla durata del video; il resto viene eliminato. Se dal punto scelto la musica non basta, l'app non parte e mostra un avviso.

**Licenze musicali.** La licenza gratuita di Mixkit consente l'uso commerciale sul web, sui social e nella pubblicità online, senza crediti. Non copre TV, radio o giochi. Leggi di persona la [licenza Mixkit](https://mixkit.co/license/) almeno una volta prima di consegnare un lavoro a un cliente. Per TV o broadcast usa musica con licenza in modalità «Propria».

### Modalità veloce
Renderizza senza motion blur, molte volte più veloce. Il motion blur moltiplica il tempo di rendering per 3–8. Tienila attiva per le bozze e disattivala per la versione finale.

### Crea video
Alla pressione, il modulo ricorda le impostazioni (tranne nome, descrizione, sito, foto e logo), viene creata la cartella del video e Claude Code parte in background. Mentre il video viene creato, il Mac non va in stop.

## 5. Mentre il video viene creato

- Un grande cronometro e le fasi spuntate: Idea → Progetto → Animazione → Audio → Rendering → Verifica → Fatto. Le fasi possono ripetersi, ad esempio una verifica seguita da una correzione e da un nuovo rendering.
- **Registro** (espandibile): cosa sta facendo Claude in questo momento.
- **Ferma** interrompe Claude e il rendering. I progressi vanno persi.
- Se chiudi la finestra durante un'esecuzione, l'app chiede se fermare il video.
- Una notifica macOS con un suono ti avvisa quando il video è pronto.

## 6. Un video finito

- Il video si riproduce direttamente nella finestra. Con più lingue, le schede sopra il player permettono di passare dall'una all'altra.
- **Apri in QuickTime** e **Mostra nel Finder**.
- **Esporta** (il file viene creato accanto al video e il Finder lo mostra):

| Opzione | Cos'è |
|---|---|
| Audio MP3 | 320 kbps, per telefono e messaggistica |
| Audio WAV | senza perdita, per il montaggio |
| MP4 per messaggistica | file più leggero, fino a 1280 px (Telegram, WhatsApp) |
| WebM per siti web | VP9 + Opus, formato leggero per pagine web |

**Il formato principale** è MP4: video H.264 + audio AAC 48 kHz stereo. Si riproduce su telefoni, app di messaggistica, social, YouTube e siti web. Il volume è intorno a −16 LUFS, un livello normale per il web.

## 7. Dove sono i file

Ogni video ha la sua cartella `~/Movies/Cinetic/<data>-<nome>/`:

| File | Cos'è |
|---|---|
| `<nome>.mp4` / `<nome>-<lingua>.mp4` | i video finiti |
| `brief.txt` | il brief esatto ricevuto da Claude |
| `meta.json` | le impostazioni del modulo e lo stato |
| `run.log` | il registro completo della sessione Claude Code |
| `thumb.jpg` | la miniatura per la galleria |
| `assets/` | le copie delle tue foto e del logo |
| `music-own.*` | una copia del tuo brano |
| `film/` | il progetto Remotion: il codice del video, `BEATS.md` (sceneggiatura), `CREDITS.md` (crediti di musica e immagini), `out/` (rendering) |

`film/node_modules` occupa ~1 GB. Quando un video ti soddisfa, puoi eliminare questa cartella. Per renderizzarlo di nuovo in futuro, esegui `npm install` nella cartella `film`.

Le impostazioni dell'app sono in `~/Movies/Cinetic/.settings.json`; il registro degli errori dell'app stessa è in `~/Movies/Cinetic/.app.log`.

## 8. Sicurezza e account

- L'app avvia Claude Code in modalità headless (`claude -p`) con la modifica dei file consentita e questo elenco di strumenti: Bash, Read, Write, Edit, Glob, Grep, Skill, Task, WebFetch, TodoWrite. Non c'è nessuno a confermare i passaggi, quindi **i comandi vengono eseguiti senza conferma**, come se premessi «Consenti» ogni volta. Claude lavora nella cartella del video e nello skill, ma tecnicamente può eseguire qualsiasi comando.
- L'app e questo repository non contengono credenziali. Ogni utente accede al **proprio** Claude Code, e l'uso viene addebitato sul suo account.
- Gli script dello skill vanno online solo per loghi con licenza aperta (Simple Icons, svgl, Wikimedia Commons) e per suoni e musica di Mixkit. Il [report Snyk](https://skills.sh/Leonxlnx/cinetic) classifica la libreria di suoni come rischio basso.

## 9. Domande frequenti

- **Niente audio.** Tramite TeamViewer o un altro accesso remoto, l'audio del Mac di solito non viene trasmesso. Esporta in MP3 o MP4, invialo a te stesso e ascoltalo sul telefono.
- **Banner «Componenti mancanti»:** manca Claude Code, lo skill cinetic, `~/.venvs/cinetic` o ffmpeg. `./scripts/check.sh` indica cosa; poi riesegui `./scripts/install.sh`.
- **Un video non è riuscito:** apri la sua cartella e leggi `run.log`; lì si vede dove Claude si è fermato.
- **Molto lento:** è normale sui Mac Intel. Per le bozze usa la modalità veloce e video brevi. I Mac con Apple Silicon renderizzano molto più velocemente.
- **Spazio esaurito:** elimina `film/node_modules` nei vecchi video.

## 10. Licenze e crediti

Il codice dell'app è distribuito con licenza MIT. Ogni componente di terze parti (lo skill cinetic, Remotion, Claude Code, ffmpeg, pywebview, Mixkit, le librerie Python) ha la propria licenza; sono elencati con i link in [CREDITS.md](../CREDITS.md).
