# Cinetic — manual de usuario

**Idiomas:** [Українська](manual.uk.md) · [English](manual.en.md) · [Deutsch](manual.de.md) · [Français](manual.fr.md) · [Italiano](manual.it.md) · [Español](manual.es.md)

Cinetic es una app para macOS que crea vídeos promocionales cortos a partir de código. Rellenas un formulario y pulsas «Crear vídeo». A partir de ahí, Claude Code con el skill [cinetic](https://github.com/Leonxlnx/cinetic) trabaja en segundo plano: crea la idea, anima, añade sonido y renderiza el vídeo final. No hace falta usar la terminal.

---

## 1. Requisitos

| Qué | Para qué |
|---|---|
| macOS 13 Ventura o posterior (Apple Silicon o Intel) | lo exige Claude Code |
| Un plan de Claude de pago: Pro, Max, Ultra, Team, Enterprise, o una cuenta de Console con clave de API | el plan gratuito no incluye Claude Code; el uso se cobra a tu cuenta |
| [Claude Code](https://code.claude.com/docs) | es quien hace el vídeo |
| Node.js 22+ | el skill cinetic y [Remotion](https://www.remotion.dev) |
| Python 3.11+ | la ventana de la app y los scripts de audio del skill |
| ffmpeg 6+ | render, miniaturas, exportación |
| ~3 GB para la instalación + ~1–1,5 GB por vídeo | cada vídeo tiene su propio proyecto de Remotion con paquetes (`node_modules`) |
| Internet | Claude, paquetes, música y logotipos |

Un vídeo tarda unas **1–2 horas** y consume buena parte de tus límites de Claude. Según las mediciones del autor del skill, una ejecución dura de media ~95 minutos y usa ~626.000 tokens.

## 2. Instalación paso a paso

### App lista (recomendado, sin Terminal)

1. Descarga `Cinetic-<versión>.dmg` de la página [Releases](https://github.com/OlexaStudio/cinetic-app/releases/latest), ábrelo y arrastra **Cinetic** a la carpeta **Applications** de la misma ventana.
2. Abre Cinetic desde Aplicaciones. macOS dice que **«no ha podido verificar»** la app: es gratuita y no está firmada con un Apple Developer ID de pago. Es lo esperado; basta con permitirla **una vez**:
   - **macOS 15 Sequoia y posteriores:** «OK» → **Ajustes del Sistema → Privacidad y seguridad** → baja hasta «Seguridad» → **«Abrir igualmente»** → contraseña o Touch ID → otra vez **«Abrir igualmente»**;
   - **macOS 13–14:** en Aplicaciones, Control-clic (o clic derecho) en Cinetic → **Abrir** → **Abrir**.

   Si macOS dice que la app «está dañada», o no aparece el botón, ejecuta una vez en el Terminal `/usr/bin/xattr -dr com.apple.quarantine /Applications/Cinetic.app`.
3. **Primer arranque.** Cinetic comprueba qué falta y ofrece instalarlo: Python y paquetes, Node.js 22, ffmpeg, Claude Code y la skill cinetic. Todo va a tu carpeta de inicio (`~/.local`, `~/.venvs/cinetic`, `~/.claude/skills`), sin contraseña de administrador y sin Terminal: unos 1,5 GB y 10–20 minutos. Cada paso envía una notificación; el registro está en `~/Movies/Cinetic/.setup.log`. Lo que ya está instalado (tu Claude Code, por ejemplo) no se reinstala.
4. Después se abre el navegador: inicia sesión con una cuenta de Claude con un **plan de pago** (Pro, Max o superior), o elige Console si tienes una clave API. Con el plan gratuito Cinetic no funciona.

**Actualizar:** descarga el DMG nuevo y arrastra Cinetic a Applications sustituyendo el anterior. **Desinstalar:** arrastra Cinetic a la Papelera; los componentes están en `~/.venvs/cinetic`, `~/.local/share/cinetic`, `~/.local/bin` y `~/.claude/skills/cinetic*`.

### Desde el Terminal (para desarrolladores)

Todo junto lleva 20–40 minutos; en los Mac Intel puede tardar más por culpa de ffmpeg (ver el paso 4). La Terminal solo se usa para instalar; después, Cinetic es una app como cualquier otra.

### Paso 0. Conoce tu Mac

Menú  → **Acerca de este Mac**.
- **macOS** debe ser la versión 13 o posterior.
- **Chip:** «Apple M1/M2/M3/M4…» significa Apple Silicon, «Intel» significa Intel. Algunos pasos de abajo dependen de ello.

### Paso 1. Abre la Terminal

Pulsa ⌘ Espacio, escribe **Terminal** y pulsa Intro.

Cómo ejecutar los comandos de este manual: copia una línea, pégala en la Terminal (⌘ V) y pulsa Intro. Si la Terminal pide una contraseña, es la de tu Mac; al escribirla no aparece nada, es normal.

### Paso 2. Herramientas de desarrollo de Apple (git y compiladores)

```bash
xcode-select --install
```
Aparece una ventana: haz clic en **Instalar** y espera 5–15 minutos. Si la Terminal responde `already installed`, este paso ya está hecho.

Comprobación: `git --version` muestra una versión, por ejemplo `git version 2.50.1`.

### Paso 3. Homebrew (gestor de paquetes)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```
El script pide tu contraseña y que pulses Intro. Al final muestra un bloque **Next steps**.

**Solo Apple Silicon:** ejecuta los dos comandos de ese bloque para que la Terminal encuentre `brew`:
```bash
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv)"
```

Comprobación: `brew --version`.

### Paso 4. Node.js, Python y ffmpeg

```bash
brew install node python@3.12 ffmpeg
```

Comprobación:
```bash
node -v                 # v22 o posterior
python3.12 --version    # Python 3.12.x
ffmpeg -version | head -1
```

**Mac Intel y ffmpeg.** En Intel, Homebrew a menudo compila desde el código fuente las dependencias de ffmpeg, y eso puede llevar horas. Si `brew install` se queda mucho tiempo en `Building…`, pulsa Ctrl+C y luego:
- instala sin ffmpeg: `brew install node python@3.12`;
- si el Mac ya tiene un ffmpeg 6+ (por ejemplo dentro de Jellyfin), crea un enlace:
  ```bash
  ln -s /Applications/Jellyfin.app/Contents/MacOS/ffmpeg /usr/local/bin/ffmpeg
  ln -s /Applications/Jellyfin.app/Contents/MacOS/ffprobe /usr/local/bin/ffprobe
  ```
- o deja `brew install ffmpeg` trabajando durante la noche.

### Paso 5. Claude Code

El instalador oficial (se actualiza solo):
```bash
curl -fsSL https://claude.ai/install.sh | bash
```
Mientras descarga no muestra nada, es normal. Cuando termine, **abre una ventana nueva de la Terminal** (⌘ N) y comprueba:
```bash
claude --version
```

Si ves `command not found: claude`, añade la carpeta de instalación al PATH y comprueba de nuevo:
```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
```

**Iniciar sesión:** ejecuta `claude`; en el navegador se abre una página de inicio de sesión. Entra con tu cuenta de Claude de pago, vuelve a la Terminal y escribe `/exit`.

Comprobación detallada: `claude doctor`.

### Paso 6. Descarga Cinetic

**Opción A — con git (recomendada, más fácil de actualizar):**
```bash
git clone https://github.com/OlexaStudio/cinetic-app.git ~/cinetic-app
```

**Opción B — como ZIP:** en la página del repositorio haz clic en **Code → Download ZIP**, descomprime el archivo, cambia el nombre de la carpeta a `cinetic-app` y muévela a tu carpeta de inicio. Después quita la marca de «descargado de Internet»:
```bash
xattr -dr com.apple.quarantine ~/cinetic-app
```

### Paso 7. Ejecuta el instalador

```bash
cd ~/cinetic-app
./scripts/install.sh
```

Las líneas marcadas con ▸ muestran qué está pasando:
1. comprobación de macOS 13+, Claude Code, Node 22+ y Python 3.11+;
2. ffmpeg (se instala con Homebrew si falta);
3. instalación del skill cinetic: `npx skills add Leonxlnx/cinetic -g -a claude-code -y`. El instalador de skills puede mostrar un resumen de seguridad marcado como **MEDIUM**. Se refiere a la biblioteca de sonidos que descarga el skill; Snyk valora el riesgo real como bajo (0,10);
4. el entorno de Python `~/.venvs/cinetic` y sus paquetes (unos cientos de MB, 5–15 minutos);
5. la copia de `Cinetic.app` a `~/Applications`.

Si ves `permission denied`, ejecuta `chmod +x scripts/*.sh` y vuelve a empezar.

### Paso 8. Comprueba que todo está en su sitio

```bash
./scripts/check.sh
```
Cada línea debe tener un ✓ verde y la última debe decir **All set**. Junto a cada ✖ rojo aparece el comando que lo soluciona.

### Paso 9. Primer arranque

1. ⌘ Espacio → **Cinetic** → Intro. Para tenerla a mano, arrastra su icono a la parte fija del Dock.
2. Si macOS bloquea la apertura: **Ajustes del Sistema → Privacidad y seguridad → «Abrir igualmente»**, o ejecuta:
   `xattr -dr com.apple.quarantine ~/Applications/Cinetic.app`
3. **Primer vídeo de prueba:** 10 s, modo rápido, una línea de descripción. En 30–60 minutos sabrás que toda la cadena funciona.

### Actualizar

```bash
cd ~/cinetic-app && git pull && ./scripts/install.sh
```
Tus vídeos y ajustes en `~/Movies/Cinetic` no se tocan. El skill cinetic se actualiza con el mismo comando `npx skills add …` (lo ejecuta `install.sh`). Claude Code instalado con el instalador oficial se actualiza solo.

### Desinstalar

```bash
rm -rf ~/Applications/Cinetic.app ~/.venvs/cinetic ~/cinetic-app
rm -rf ~/.claude/skills/cinetic ~/.claude/skills/cinetic-studio
```
Borra la carpeta de vídeos `~/Movies/Cinetic` solo si ya no necesitas los vídeos. Los paquetes de Homebrew (`node`, `python@3.12`, `ffmpeg`) pueden quedarse o eliminarse con `brew uninstall`.

### Instalación manual (sin el script)

Si prefieres ver cada paso, esto es exactamente lo que hace `install.sh`:
```bash
npx -y skills add Leonxlnx/cinetic -g -a claude-code -y
python3.12 -m venv ~/.venvs/cinetic
~/.venvs/cinetic/bin/pip install --upgrade pip
~/.venvs/cinetic/bin/pip install -r ~/cinetic-app/requirements.txt
mkdir -p ~/Applications ~/Movies/Cinetic
cp -R ~/cinetic-app/app/Cinetic.app ~/Applications/
```

### Si algo sale mal

| Lo que ves | Qué hacer |
|---|---|
| `zsh: command not found: brew` | en Apple Silicon, ejecuta los dos comandos `shellenv` del paso 3 |
| `Node 18 found; the cinetic skill needs Node 22+` | `brew upgrade node` |
| `claude: command not found` | el comando del PATH del paso 5 y luego una ventana nueva de la Terminal |
| el instalador dice «Claude Code not found» aunque está instalado | abre una ventana nueva de la Terminal o indica la ruta: `export CINETIC_CLAUDE=/ruta/a/claude` |
| `Could not build wheels for llvmlite` (Intel) | los paquetes no se instalaron desde el `requirements.txt` del repositorio, que fija versiones compatibles con Intel; vuelve a ejecutar `install.sh` |
| `brew install ffmpeg` compila durante horas (Intel) | Ctrl+C y enlace a un ffmpeg ya listo (paso 4) |
| la app no se abre o se cierra al instante | lee `~/Movies/Cinetic/.app.log`; comprueba `~/.venvs/cinetic/bin/python -c "import webview"` |
| un aviso «Faltan componentes» en la ventana | `./scripts/check.sh` muestra qué falta |
| «la app está dañada» / «desarrollador no identificado» | el comando `xattr` del paso 9 |

## 3. La ventana

- **Panel izquierdo:** «Nuevo vídeo», la galería «Mis vídeos» con miniaturas y estado (punto verde: listo, naranja parpadeante: en curso, rojo: error), «Abrir carpeta».
- **Arriba a la derecha:** el selector de tema (☀️ claro, 🌙 oscuro, 🖥 sistema) y el idioma de la interfaz (UA, EN, DE, FR, IT, ES). Ambas opciones se recuerdan; el tema también cambia el marco de la ventana de macOS.

## 4. Crear un vídeo

### Qué promocionamos y descripción
El nombre del producto, la web o la marca (obligatorio) y una descripción breve: qué es, para quién, el mensaje clave, 2–3 ventajas. **La descripción puede estar en cualquier idioma.** El idioma de los textos dentro del vídeo se elige aparte (ver más abajo).

### Fotos y logo (opcional)
- **Logo:** un archivo PNG, SVG o JPG. Claude lo usa como marca y nunca lo redibuja.
- **Fotos:** hasta 30 archivos (JPG, PNG, WebP, HEIC del iPhone). Las miniaturas aparecen en el formulario; para quitar una, usa su ×.
- Los HEIC se convierten automáticamente a JPG al empezar.
- Un «!» amarillo significa que la foto mide menos de 1280 px y puede verse borrosa en el vídeo.
- Claude construye el vídeo alrededor de tus fotos y nunca las sustituye por imágenes de stock. Todas las fotos reciben una misma corrección de color y cobran vida: travellings lentos, máscaras, un efecto de «revelado», comparaciones antes/después. Una foto solo se descarta si se ve borrosa al tamaño en que se mostraría, y Claude indica cada foto descartada.
- **Consejo:** funcionan mejor las fotos luminosas y nítidas desde 1920 px con un motivo claro. 5–10 buenas fotos valen más que 30 variadas.

### Tipo de vídeo
| Tipo | Para qué |
|---|---|
| Teaser de lanzamiento | intriga e idea clave |
| Bucle de función | muestra una función |
| Cortinilla de logo | animación corta del logo (la duración pasa a 6 s) |
| Vertical redes | vídeo vertical (el formato cambia a 9:16) |

### Formato y duración
- **Formatos:** 16:9 (YouTube, web, 1920×1080), 9:16 (Reels, TikTok, Shorts, 1080×1920), 1:1 (feed, 1080×1080).
- **Duración:** 6, 10, 15, 20, 25 o 30 s. Los vídeos más largos tardan proporcionalmente más en renderizarse.

### Idiomas del texto en pantalla
- Elige uno o varios: English, Українська, Deutsch, Français, Italiano, Español, עברית. Un número junto a cada idioma elegido indica el orden; **el primero es el idioma principal**.
- El vídeo se construye una vez en el idioma principal. Cada idioma adicional se renderiza en su propio archivo, con la misma animación y el texto traducido. Los nombres de marca no se traducen; el hebreo se lee de derecha a izquierda.
- Cada idioma adicional es un render más, unos +10–20 minutos.
- Los archivos se llaman `nombre-uk.mp4`, `nombre-en.mp4`, etc. Con un solo idioma, el archivo se llama simplemente `nombre.mp4`.

### Marca, colores, web
- **Marca:** texto libre sobre estilo, fuente y tono. Tiene prioridad sobre el estilo por defecto.
- **Colores de marca:** acento y fondo, elegidos con el cuentagotas.
- **Sitio web:** un enlace que Claude estudia para tomar el estilo de la marca.

### Sonido y música
- **Sonido:** efectos sincronizados con el movimiento. Si lo desactivas, el vídeo será mudo.
- **Música → Auto:** Claude elige de la biblioteca integrada del skill: 39 pistas con tempo y pulsos medidos (31 de Mixkit, 8 con licencia CC BY) más los efectos de sonido de Mixkit. Se prefieren las pistas que no exigen atribución; cualquier atribución necesaria se anota en `film/CREDITS.md`.
- **Música → Propia:** elige tu propia pista (MP3, WAV, M4A, AAC, AIFF, FLAC). Su duración aparece al lado.
  - **Cómo se elige el fragmento:** el script del skill mide el tempo (BPM) y los pulsos, y luego busca un punto de inicio en el que el momento clave del vídeo coincida con una subida de la música. Los cortes y movimientos caen a tempo. El final es solo música: se desvanece o se corta, y los últimos 0,5–1 s son silencio.
  - **Campo «Empezar en»:** vacío, elige Claude. `1:05` o `65` hace que la pista empiece exactamente ahí.
  - **Duración:** la pista debe ser más larga que el vídeo, al menos 10–15 s más. No hace falta recortarla a la duración del vídeo; lo que sobra se corta. Si desde el punto elegido no hay música suficiente, la app no arranca y muestra un aviso.

**Licencias de música.** La licencia gratuita de Mixkit permite el uso comercial en la web, las redes sociales y la publicidad online sin atribución. No cubre televisión, radio ni videojuegos. Lee tú mismo la [licencia de Mixkit](https://mixkit.co/license/) una vez antes de entregar un trabajo a un cliente. Para televisión o emisión, usa música con licencia en el modo «Propia».

### Modo rápido
Renderiza sin desenfoque de movimiento, varias veces más rápido. El desenfoque de movimiento multiplica el tiempo de render por 3–8. Déjalo activado para los borradores y desactívalo para la versión final.

### Crear vídeo
Al pulsar, el formulario recuerda tus ajustes (excepto el nombre, la descripción, la web, las fotos y el logo), se crea la carpeta del vídeo y Claude Code arranca en segundo plano. Mientras se crea el vídeo, el Mac no se duerme.

## 5. Mientras se crea el vídeo

- Un gran cronómetro y etapas marcadas: Idea → Proyecto → Animación → Sonido → Render → Revisión → Listo. Las etapas pueden repetirse, por ejemplo una revisión seguida de una corrección y otro render.
- **Registro** (desplegable): qué está haciendo Claude ahora mismo.
- **Detener** finaliza Claude y el render. El progreso se pierde.
- Si cierras la ventana durante una ejecución, la app pregunta si detener el vídeo.
- Una notificación de macOS con sonido te avisa cuando el vídeo está listo.

## 6. Un vídeo terminado

- El vídeo se reproduce directamente en la ventana. Con varios idiomas, las pestañas sobre el reproductor permiten cambiar entre ellos.
- **Abrir en QuickTime** y **Mostrar en Finder**.
- **Exportar** (el archivo aparece junto al vídeo y el Finder lo muestra):

| Opción | Qué es |
|---|---|
| Audio MP3 | 320 kbps, para el móvil y la mensajería |
| Audio WAV | sin pérdida, para edición |
| MP4 para mensajería | archivo más ligero, hasta 1280 px (Telegram, WhatsApp) |
| WebM para web | VP9 + Opus, formato ligero para páginas web |

**El formato principal** es MP4: vídeo H.264 + audio AAC 48 kHz estéreo. Se reproduce en móviles, apps de mensajería, redes sociales, YouTube y sitios web. El volumen ronda los −16 LUFS, un nivel normal para la web.

## 7. Dónde están los archivos

Cada vídeo tiene su propia carpeta `~/Movies/Cinetic/<fecha>-<nombre>/`:

| Archivo | Qué es |
|---|---|
| `<nombre>.mp4` / `<nombre>-<idioma>.mp4` | los vídeos terminados |
| `brief.txt` | el encargo exacto que recibió Claude |
| `meta.json` | los ajustes del formulario y el estado |
| `run.log` | el registro completo de la sesión de Claude Code |
| `thumb.jpg` | la miniatura de la galería |
| `assets/` | copias de tus fotos y tu logo |
| `music-own.*` | una copia de tu pista |
| `film/` | el proyecto de Remotion: el código del vídeo, `BEATS.md` (guion), `CREDITS.md` (créditos de música e imágenes), `out/` (renders) |

`film/node_modules` ocupa ~1 GB. Cuando un vídeo te guste, puedes borrar esa carpeta. Para volver a renderizarlo más adelante, ejecuta `npm install` en la carpeta `film`.

Los ajustes de la app están en `~/Movies/Cinetic/.settings.json`; el registro de errores de la propia app, en `~/Movies/Cinetic/.app.log`.

## 8. Seguridad y cuenta

- La app ejecuta Claude Code en modo headless (`claude -p`) con la edición de archivos permitida y esta lista de herramientas: Bash, Read, Write, Edit, Glob, Grep, Skill, Task, WebFetch, TodoWrite. No hay nadie para aprobar los pasos, así que **los comandos se ejecutan sin confirmación**, como si pulsaras «Permitir» cada vez. Claude trabaja en la carpeta del vídeo y en el skill, pero técnicamente puede ejecutar cualquier comando.
- La app y este repositorio no contienen credenciales. Cada usuario inicia sesión en **su propio** Claude Code, y el uso se cobra a su cuenta.
- Los scripts del skill solo se conectan a internet para logotipos con licencia abierta (Simple Icons, svgl, Wikimedia Commons) y para sonidos y música de Mixkit. El [informe de Snyk](https://skills.sh/Leonxlnx/cinetic) califica la biblioteca de sonidos como riesgo bajo.

## 9. Preguntas frecuentes

- **No se oye nada.** A través de TeamViewer u otro acceso remoto, el sonido del Mac normalmente no se transmite. Exporta en MP3 o MP4, envíatelo y escúchalo en el móvil.
- **Aviso «Faltan componentes»:** falta Claude Code, el skill cinetic, `~/.venvs/cinetic` o ffmpeg. `./scripts/check.sh` indica qué; luego vuelve a ejecutar `./scripts/install.sh`.
- **Un vídeo ha fallado:** abre su carpeta y lee `run.log`; ahí se ve dónde se detuvo Claude.
- **Muy lento:** es normal en los Mac Intel. Para borradores, usa el modo rápido y vídeos cortos. Los Mac con Apple Silicon renderizan mucho más rápido.
- **Te quedas sin espacio:** borra `film/node_modules` en los vídeos antiguos.

## 10. Licencias y créditos

El código de la app se distribuye con licencia MIT. Cada componente de terceros (el skill cinetic, Remotion, Claude Code, ffmpeg, pywebview, Mixkit, las bibliotecas de Python) tiene su propia licencia; se enumeran con enlaces en [CREDITS.md](../CREDITS.md).
