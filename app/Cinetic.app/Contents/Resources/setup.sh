#!/bin/zsh
# First-run setup for Cinetic.app: installs what the app needs into the user's home folder,
# with macOS dialogs and notifications instead of a terminal. Needs no admin password.
#
#   setup.sh --check   exit 0 when everything is in place (used by the launcher on every start)
#   setup.sh           install what is missing; exit 0 when the app can start
#
# What goes where (nothing outside the home folder):
#   ~/.local/bin                      uv, node/npm/npx links, ffmpeg, ffprobe, claude
#   ~/.local/share/cinetic/node       Node.js 22
#   ~/.venvs/cinetic                  Python 3.12 (managed by uv) with the packages from requirements.txt
#   ~/.claude/skills/cinetic*         the cinetic skill (github.com/Leonxlnx/cinetic)
#
# For tests: CINETIC_BASE_PATH replaces the system part of PATH,
# CINETIC_SETUP_YES=1 answers every dialog with the default button and skips sign-in.
setopt pipefail
RES="${0:A:h}"
VENV="$HOME/.venvs/cinetic"
BIN="$HOME/.local/bin"
SHARE="$HOME/.local/share/cinetic"
SKILLS="$HOME/.claude/skills"
LOG="$HOME/Movies/Cinetic/.setup.log"
ICON="$RES/AppIcon.icns"
export PATH="$BIN:$HOME/.claude/local:${CINETIC_BASE_PATH:-/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin}"
export UV_PYTHON_PREFERENCE=only-managed     # never probe /usr/bin/python3: without developer tools it opens an install prompt
mkdir -p "$BIN" "$SHARE" "$SKILLS" "${LOG:h}"

case "$(uname -m)" in arm64) ARCH=arm64 NODE_ARCH=arm64 FF_ARCH=arm64 ;; *) ARCH=x86_64 NODE_ARCH=x64 FF_ARCH=amd64 ;; esac

# ---------------------------------------------------------------- what is missing
# The full import takes seconds (librosa pulls in numba): do it once, then remember it in a marker file
have_python() {
  [[ -x "$VENV/bin/python" ]] || return 1
  [[ -f "$VENV/.cinetic-ok" ]] && { "$VENV/bin/python" -c "import webview" 2>/dev/null; return; }
  "$VENV/bin/python" -c "import webview, numpy, scipy, soundfile, pyloudnorm, cv2, librosa, fontTools, brotli, uharfbuzz, PIL" 2>/dev/null \
    && touch "$VENV/.cinetic-ok"
}
have_node()   { command -v node >/dev/null && (( $(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || echo 0) >= 22 )); }
have_ffmpeg() { command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null; }
have_claude() { command -v claude >/dev/null; }
have_skill()  { [[ -f "$SKILLS/cinetic/SKILL.md" ]]; }
signed_in()   { have_claude && claude auth status 2>/dev/null | grep -q '"loggedIn": *true'; }

missing=()
have_python || missing+=(python)
have_node   || missing+=(node)
have_ffmpeg || missing+=(ffmpeg)
have_claude || missing+=(claude)
have_skill  || missing+=(skill)

if [[ "$1" == "--check" ]]; then
  (( ${#missing} == 0 )) && signed_in && exit 0
  exit 1
fi

# ---------------------------------------------------------------- language and texts
lang="$(plutil -extract ui_lang raw -o - "$HOME/Movies/Cinetic/.settings.json" 2>/dev/null)"
[[ -z "$lang" ]] && lang="$(defaults read -g AppleLanguages 2>/dev/null | sed -n 2p | tr -d ' ",' | cut -c1-2)"
[[ "$lang" == (uk|en|de|fr|it|es) ]] || lang=en

typeset -A T
case $lang in
uk) T=(
  intro "Cinetic потрібні безкоштовні компоненти: %s.\n\nВони встановлюються у вашу домашню теку: пароль адміністратора не потрібен, Термінал теж. Завантаження близько 1,5 ГБ, 10–20 хвилин.\n\nВажливо: фільми робить Claude Code, а він працює лише з платним тарифом Claude (Pro, Max…) або з ключем Console API. На безкоштовному тарифі Cinetic не працює."
  install "Встановити" cancel "Скасувати" hide "Сховати"
  working "Cinetic встановлює компоненти. Можна працювати далі: про кожен крок прийде сповіщення, а коли все буде готово, Cinetic відкриється сам."
  python "Python і пакети" node "Node.js" ffmpeg "ffmpeg" claude "Claude Code" skill "скіл cinetic"
  step "Встановлюю: %s"
  login "Увійдіть у Claude: зараз відкриється браузер. Використайте акаунт із тарифом Pro, Max або вищим (чи Console, якщо у вас ключ API), а потім поверніться сюди."
  continue "Продовжити"
  loginfail "Вхід у Claude не завершився. Можна відкрити Термінал де вхід уже запущено: лише увійдіть у браузері. Або спробуйте ще раз пізніше: Cinetic запитає знову при наступному запуску."
  terminal "Відкрити Термінал" later "Пізніше"
  failed "Не вдалося встановити: %s.\n\nПеревірте інтернет і спробуйте ще раз (просто відкрийте Cinetic). Подробиці — у журналі."
  openlog "Відкрити журнал" ok "OK"
  done "Cinetic готовий до роботи." ) ;;
de) T=(
  intro "Cinetic braucht kostenlose Komponenten: %s.\n\nSie werden in Ihren Benutzerordner installiert: kein Administratorpasswort, kein Terminal. Download etwa 1,5 GB, 10–20 Minuten.\n\nWichtig: Die Filme macht Claude Code, und das läuft nur mit einem bezahlten Claude-Tarif (Pro, Max …) oder einem Console-API-Schlüssel. Mit dem kostenlosen Tarif funktioniert Cinetic nicht."
  install "Installieren" cancel "Abbrechen" hide "Ausblenden"
  working "Cinetic installiert Komponenten. Sie können weiterarbeiten: Zu jedem Schritt kommt eine Mitteilung, und wenn alles fertig ist, öffnet sich Cinetic von selbst."
  python "Python und Pakete" node "Node.js" ffmpeg "ffmpeg" claude "Claude Code" skill "Skill cinetic"
  step "Wird installiert: %s"
  login "Melden Sie sich bei Claude an: Gleich öffnet sich der Browser. Nutzen Sie ein Konto mit Pro, Max oder höher (oder Console, wenn Sie einen API-Schlüssel haben) und kommen Sie dann hierher zurück."
  continue "Weiter"
  loginfail "Die Anmeldung bei Claude wurde nicht abgeschlossen. Sie können das Terminal öffnen, in dem die Anmeldung schon läuft: nur noch im Browser anmelden. Oder später erneut versuchen: Cinetic fragt beim nächsten Start wieder."
  terminal "Terminal öffnen" later "Später"
  failed "Installation fehlgeschlagen: %s.\n\nPrüfen Sie die Internetverbindung und versuchen Sie es erneut (einfach Cinetic öffnen). Details stehen im Protokoll."
  openlog "Protokoll öffnen" ok "OK"
  done "Cinetic ist bereit." ) ;;
fr) T=(
  intro "Cinetic a besoin de composants gratuits : %s.\n\nIls s’installent dans votre dossier personnel : ni mot de passe administrateur, ni Terminal. Environ 1,5 Go à télécharger, 10 à 20 minutes.\n\nImportant : les films sont faits par Claude Code, qui ne fonctionne qu’avec une offre Claude payante (Pro, Max…) ou une clé API Console. Avec l’offre gratuite, Cinetic ne fonctionne pas."
  install "Installer" cancel "Annuler" hide "Masquer"
  working "Cinetic installe ses composants. Vous pouvez continuer à travailler : une notification arrive à chaque étape, et Cinetic s’ouvrira tout seul quand tout sera prêt."
  python "Python et paquets" node "Node.js" ffmpeg "ffmpeg" claude "Claude Code" skill "skill cinetic"
  step "Installation : %s"
  login "Connectez-vous à Claude : le navigateur va s’ouvrir. Utilisez un compte Pro, Max ou supérieur (ou Console si vous avez une clé API), puis revenez ici."
  continue "Continuer"
  loginfail "La connexion à Claude n’a pas abouti. Vous pouvez ouvrir le Terminal où la connexion est déjà lancée : il suffit de vous connecter dans le navigateur. Ou réessayez plus tard : Cinetic redemandera au prochain lancement."
  terminal "Ouvrir le Terminal" later "Plus tard"
  failed "Échec de l’installation : %s.\n\nVérifiez la connexion Internet et réessayez (ouvrez simplement Cinetic). Les détails sont dans le journal."
  openlog "Ouvrir le journal" ok "OK"
  done "Cinetic est prêt." ) ;;
it) T=(
  intro "Cinetic ha bisogno di componenti gratuiti: %s.\n\nVengono installati nella tua cartella Inizio: nessuna password di amministratore, nessun Terminale. Circa 1,5 GB da scaricare, 10–20 minuti.\n\nImportante: i film li crea Claude Code, che funziona solo con un piano Claude a pagamento (Pro, Max…) o con una chiave API Console. Con il piano gratuito Cinetic non funziona."
  install "Installa" cancel "Annulla" hide "Nascondi"
  working "Cinetic sta installando i componenti. Puoi continuare a lavorare: per ogni passaggio arriva una notifica e, quando tutto è pronto, Cinetic si apre da solo."
  python "Python e pacchetti" node "Node.js" ffmpeg "ffmpeg" claude "Claude Code" skill "skill cinetic"
  step "Installazione: %s"
  login "Accedi a Claude: tra poco si apre il browser. Usa un account Pro, Max o superiore (oppure Console se hai una chiave API), poi torna qui."
  continue "Continua"
  loginfail "L’accesso a Claude non è stato completato. Puoi aprire il Terminale dove l’accesso è già avviato: devi solo accedere nel browser. Oppure riprova più tardi: Cinetic lo chiederà di nuovo al prossimo avvio."
  terminal "Apri Terminale" later "Più tardi"
  failed "Installazione non riuscita: %s.\n\nControlla la connessione a Internet e riprova (basta aprire Cinetic). I dettagli sono nel registro."
  openlog "Apri registro" ok "OK"
  done "Cinetic è pronto." ) ;;
es) T=(
  intro "Cinetic necesita componentes gratuitos: %s.\n\nSe instalan en tu carpeta de inicio: sin contraseña de administrador y sin Terminal. Unos 1,5 GB de descarga, 10–20 minutos.\n\nImportante: los vídeos los hace Claude Code, que solo funciona con un plan de pago de Claude (Pro, Max…) o con una clave API de Console. Con el plan gratuito Cinetic no funciona."
  install "Instalar" cancel "Cancelar" hide "Ocultar"
  working "Cinetic está instalando los componentes. Puedes seguir trabajando: llegará una notificación en cada paso y, cuando todo esté listo, Cinetic se abrirá solo."
  python "Python y paquetes" node "Node.js" ffmpeg "ffmpeg" claude "Claude Code" skill "skill cinetic"
  step "Instalando: %s"
  login "Inicia sesión en Claude: ahora se abrirá el navegador. Usa una cuenta Pro, Max o superior (o Console si tienes una clave API) y después vuelve aquí."
  continue "Continuar"
  loginfail "No se completó el inicio de sesión en Claude. Puedes abrir el Terminal con el inicio de sesión ya en marcha: solo tienes que iniciar sesión en el navegador. O inténtalo más tarde: Cinetic lo volverá a pedir en el próximo arranque."
  terminal "Abrir Terminal" later "Más tarde"
  failed "No se pudo instalar: %s.\n\nComprueba la conexión a Internet y vuelve a intentarlo (basta con abrir Cinetic). Los detalles están en el registro."
  openlog "Abrir registro" ok "OK"
  done "Cinetic está listo." ) ;;
*) T=(
  intro "Cinetic needs some free components: %s.\n\nThey are installed into your home folder: no administrator password and no Terminal. About 1.5 GB to download, 10–20 minutes.\n\nImportant: the films are made by Claude Code, which only works with a paid Claude plan (Pro, Max…) or a Console API key. Cinetic does not work on the free plan."
  install "Install" cancel "Cancel" hide "Hide"
  working "Cinetic is installing its components. You can keep working: a notification comes with every step, and Cinetic opens by itself when everything is ready."
  python "Python and packages" node "Node.js" ffmpeg "ffmpeg" claude "Claude Code" skill "the cinetic skill"
  step "Installing: %s"
  login "Sign in to Claude: your browser opens now. Use an account with Pro, Max or higher (or Console if you have an API key), then come back here."
  continue "Continue"
  loginfail "Signing in to Claude did not finish. You can open Terminal with the sign-in already started: just sign in in the browser. Or try again later: Cinetic asks again on the next start."
  terminal "Open Terminal" later "Later"
  failed "Could not install: %s.\n\nCheck the internet connection and try again (just open Cinetic). Details are in the log."
  openlog "Open Log" ok "OK"
  done "Cinetic is ready." ) ;;
esac

# ---------------------------------------------------------------- dialogs
# dialog <text> <button>... → the button pressed (the last one is the default); empty when closed
dialog() {
  if [[ -n "$CINETIC_SETUP_YES" ]]; then print -r -- "${@[-1]}"; return; fi
  osascript - "$ICON" "$@" <<'EOF' 2>/dev/null
on run argv
  set t to item 2 of argv
  set btns to items 3 thru -1 of argv
  try
    set ic to POSIX file (item 1 of argv) as alias
    return button returned of (display dialog t buttons btns default button (count of btns) with title "Cinetic" with icon ic)
  on error number n
    if n is -128 then return ""
    return button returned of (display dialog t buttons btns default button (count of btns) with title "Cinetic" with icon note)
  end try
end run
EOF
}
notify() {
  [[ -n "$CINETIC_SETUP_YES" ]] && { print -r -- "• $1"; return; }
  osascript -e 'on run argv' -e 'display notification (item 1 of argv) with title "Cinetic"' -e 'end run' "$1" 2>/dev/null
}
working_pid=""
show_working() {   # a dialog that stays while the work goes on; closed when it ends
  [[ -n "$CINETIC_SETUP_YES" ]] && return
  osascript - "$ICON" "$T[working]" "$T[hide]" <<'EOF' >/dev/null 2>&1 &
on run argv
  try
    display dialog (item 2 of argv) buttons {item 3 of argv} default button 1 with title "Cinetic" with icon (POSIX file (item 1 of argv) as alias) giving up after 7200
  end try
end run
EOF
  working_pid=$!
}
hide_working() { [[ -n "$working_pid" ]] && kill $working_pid 2>/dev/null; working_pid=""; }
fail() {
  hide_working
  print "\n✖ $1" >>"$LOG"
  local b=$(dialog "$(printf "$T[failed]" "$1")" "$T[openlog]" "$T[ok]")
  [[ "$b" == "$T[openlog]" ]] && open -a Console "$LOG"
  exit 1
}

# ---------------------------------------------------------------- install steps
# step <name> <function>: notification, log, stop with a dialog on failure
step() {
  notify "$(printf "$T[step]" "$1")"
  print "\n=== $1 — $(date '+%F %T')" >>"$LOG"
  "$2" >>"$LOG" 2>&1 || fail "$1"
}

ensure_uv() {
  command -v uv >/dev/null && return
  curl -fsSL https://astral.sh/uv/install.sh | env UV_NO_MODIFY_PATH=1 UV_INSTALL_DIR="$BIN" sh
  command -v uv >/dev/null
}
install_python() {
  ensure_uv || return 1
  uv python install 3.12 || return 1
  [[ -x "$VENV/bin/python" ]] && "$VENV/bin/python" -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" 2>/dev/null \
    || { rm -rf "$VENV"; uv venv --python 3.12 "$VENV" || return 1; }
  rm -f "$VENV/.cinetic-ok"
  uv pip install --python "$VENV/bin/python" -r "$RES/requirements.txt" || return 1
  have_python
}
install_node() {
  local base=https://nodejs.org/dist/latest-v22.x name sums
  sums="$(curl -fsSL $base/SHASUMS256.txt)" || return 1
  name="$(print -r -- "$sums" | awk -v a="darwin-$NODE_ARCH.tar.gz" '$2 ~ a"$" {print $2; exit}')"
  [[ -n "$name" ]] || return 1
  curl -fL --retry 3 -o "$SHARE/$name" "$base/$name" || return 1
  print -r -- "$sums" | grep " $name\$" | (cd "$SHARE" && shasum -a 256 -c -) || return 1
  rm -rf "$SHARE/node" && mkdir -p "$SHARE/node"
  tar -xzf "$SHARE/$name" -C "$SHARE/node" --strip-components 1 && rm -f "$SHARE/$name" || return 1
  for t in node npm npx; do ln -sf "$SHARE/node/bin/$t" "$BIN/$t"; done
  have_node
}
install_ffmpeg() {
  # latest release build (not a snapshot) for this Mac from ffmpeg.martin-riedl.de, checked by SHA-256
  local site=https://ffmpeg.martin-riedl.de dir
  dir="$(curl -fsSL $site/ | grep -oE "/download/macos/$FF_ARCH/[0-9]+_[0-9][0-9.]*/ffmpeg\.zip" | head -1)"
  dir="${dir%/ffmpeg.zip}"
  [[ -n "$dir" ]] || return 1
  for t in ffmpeg ffprobe; do
    curl -fL --retry 3 -o "$SHARE/$t.zip" "$site$dir/$t.zip" || return 1
    [[ "$(shasum -a 256 "$SHARE/$t.zip" | cut -d' ' -f1)" == "$(curl -fsSL "$site$dir/$t.zip.sha256" | grep -oE '[0-9a-f]{64}' | head -1)" ]] || return 1
    unzip -oq "$SHARE/$t.zip" -d "$BIN" && rm -f "$SHARE/$t.zip" && chmod +x "$BIN/$t" || return 1
  done
  have_ffmpeg
}
install_claude() {
  curl -fsSL https://claude.ai/install.sh | bash || return 1
  have_claude
}
install_skill() {
  # the GitHub archive instead of "npx skills add": that needs git, which a Mac without developer tools lacks
  local tmp="$SHARE/skill-src"
  rm -rf "$tmp" && mkdir -p "$tmp"
  curl -fsSL https://codeload.github.com/Leonxlnx/cinetic/tar.gz/refs/heads/main | tar -xz -C "$tmp" --strip-components 1 || return 1
  [[ -f "$tmp/skills/cinetic/SKILL.md" ]] || return 1
  for s in "$tmp"/skills/*(/); do rm -rf "$SKILLS/${s:t}" && cp -R "$s" "$SKILLS/"; done
  rm -rf "$tmp"
  have_skill
}

# ---------------------------------------------------------------- run
if (( ${#missing} > 0 )); then
  names=()
  for m in $missing; do names+=("$T[$m]"); done
  [[ "$(dialog "$(printf "$T[intro]" "${(j:, :)names}")" "$T[cancel]" "$T[install]")" == "$T[install]" ]] || exit 1
  print "Cinetic setup $(date '+%F %T'), macOS $(sw_vers -productVersion), $ARCH, missing: $missing" >>"$LOG"
  show_working
  have_ffmpeg || step "$T[ffmpeg]" install_ffmpeg
  have_node   || step "$T[node]"   install_node
  have_claude || step "$T[claude]" install_claude
  have_skill  || step "$T[skill]"  install_skill
  have_python || step "$T[python]" install_python
  hide_working
fi

if ! signed_in && [[ -z "$CINETIC_SETUP_YES" ]]; then
  [[ "$(dialog "$T[login]" "$T[cancel]" "$T[continue]")" == "$T[continue]" ]] || exit 1
  # opens the browser and waits for it; ten minutes at most
  claude auth login >>"$LOG" 2>&1 </dev/null &
  login_pid=$!
  for i in {1..600}; do kill -0 $login_pid 2>/dev/null || break; sleep 1; done
  kill $login_pid 2>/dev/null
  if ! signed_in; then
    if [[ "$(dialog "$T[loginfail]" "$T[later]" "$T[terminal]")" == "$T[terminal]" ]]; then
      osascript -e 'on run argv' -e 'tell application "Terminal"' -e 'activate' -e 'do script (item 1 of argv)' \
        -e 'end tell' -e 'end run' "export PATH=\"$BIN:\$PATH\"; claude auth login" >/dev/null 2>&1
    fi
    exit 1
  fi
fi

notify "$T[done]"
exit 0
