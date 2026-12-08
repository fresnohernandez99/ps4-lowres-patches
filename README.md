# PS4 low-resolution patches

**English** · [Español](#español)

GoldHEN patches that make PS4 games render below their usual resolution, for a steadier frame rate and a cooler console: fewer pixels to draw means less work for the GPU.

Some games can only go below 720p with help. For those, a small GnmScale effect in this repository stretches the picture back to full screen. Others have a resolution scale of their own and need nothing else.

![Bloodborne rendering at 640x360, stretched to full screen, 60 FPS](games/bloodborne/screenshots/05-gameplay-360p.jpg)

## Supported games

| Game | Title ID | Version | Render sizes | Needs GnmScale | Status | Guide |
|---|---|---|---|---|---|---|
| Bloodborne | `CUSA00900` | 1.09 | 960×540, 640×360 | yes | tested on console | [games/bloodborne](games/bloodborne/README.md) |
| Red Dead Redemption 2 | `CUSA08519` | 1.32 | 1440×810, 1280×720, 960×540, 640×360 | no | 540p and 360p tested on console | [games/red-dead-redemption-2](games/red-dead-redemption-2/README.md) |

The Red Dead Redemption 2 file also has a frame-rate unlock and patches that force the game's graphics settings down; its guide says which of those are tested.

A patch only works on the exact game version listed, because it changes fixed addresses in that version's executable.

## What is in this repository

| Path | What it is |
|---|---|
| `games/<game>/` | One folder per game: the GoldHEN patch file (`<TITLE_ID>.xml`), a guide with screenshots, and any game-specific notes. |
| `gnmscale/CornerStretch.fx` | Shared GnmScale effect that stretches the top-left corner of the frame to the whole screen. |
| `skills/ps4-patches/` | A Claude Code skill and helper script for making your own patches. See [Make your own resolutions](#make-your-own-resolutions). |

## Requirements

- A PS4 running **GoldHEN** with game patches enabled.
- The game in the title ID and version listed in the table.
- For games marked "Needs GnmScale": the **GnmScale** plugin and its app installed on the console.
- A way to copy files to the console, such as the GoldHEN FTP server (port 2121).

## Install

1. Copy the game's `<TITLE_ID>.xml` to `/data/GoldHEN/patches/xml/` on the console, replacing the file with the same name.
2. If the game needs GnmScale, copy `gnmscale/CornerStretch.fx` to `/data/GnmScale/reshade/Shaders/`. This is done once; the same file serves every game.

Each patch file is the stock one from the GoldHEN patch database with the low-resolution patches added, so the game's other patches keep working.

Updating patches from the GoldHEN menu replaces the XML files with the stock ones. Copy the files from this repository again afterwards.

## Use

1. On the game icon press OPTIONS, open the GoldHEN patch menu and turn on **one** resolution patch.
2. If the patch name says it needs the GnmScale stretch (games marked "Needs GnmScale" only), open the GnmScale app, make the plugin active for the game, turn **ReShade effects** on and turn on the technique named in the patch's note.
3. Close and reopen the game. Patches load when the game boots.

Each game's guide shows these steps with screenshots.

## The CornerStretch effect

Games marked "Needs GnmScale" draw a small picture in the top-left corner of a 1280×720 screen. Each technique enlarges one corner size to the whole screen:

| Technique | Corner it stretches | Use with |
|---|---|---|
| `CornerStretch_960x540` | 960×540 of a 1280×720 frame | 540p patches |
| `CornerStretch_640x360` | 640×360 of a 1280×720 frame | 360p patches |

Turn on only the technique that matches the patch. In GnmScale set the upscaling model to *Off* so the plugin does not spend GPU time on anything else.

## Make your own resolutions

The repository ships a [Claude Code](https://claude.com/claude-code) skill, `ps4-patches`, in the `skills/ps4-patches/` folder: `SKILL.md` is the guide and `scripts/ps4patch.py` is the helper script. It holds what was learned making these patches: the GoldHEN patch file format, how the on/off switches work, the usual ways games store their resolution, the method used here to go below 720p, and how to read a crash. With it you can ask for a resolution that is not in the repository, or start on a game that is not supported yet.

### With Claude Code

1. Clone the repository and open it in Claude Code. The skill loads by itself through a link in the hidden `.claude/skills/` folder. If the link did not survive on your system (it can happen on Windows), copy `skills/ps4-patches/` into `.claude/skills/`.
2. Turn on the FTP server in GoldHEN and tell Claude the console's address.
3. Ask for what you want, for example:
   - "Make a 480p patch for Bloodborne."
   - "Which patches are on for Bloodborne on my console?"
   - "Add a 540p patch for *(game)*, version *(x.xx)*."
4. Restart the game when asked, and take a screenshot with the SHARE button if Claude asks what is on screen. It downloads the screenshot from the console itself.

A new size for a supported game is quick: it is the same patch with other numbers, plus a matching technique in `CornerStretch.fx`. A new game takes longer. Claude needs the game running to download its executable from the console, and several rounds of restarting and screenshots; some games may not have a workable patch at all.

### Without Claude Code

The helper script works on its own (Python 3, no extra packages). To add 848×480 to Bloodborne from the 540p patch:

```
S=skills/ps4-patches/scripts/ps4patch.py

python3 $S derive CUSA00900 \
    --from "Resolution Patch (540p, needs GnmScale stretch)" \
    --name "Resolution Patch (480p, needs GnmScale stretch)" \
    --res 848x480 -o games/bloodborne/CUSA00900.xml

python3 $S check CUSA00900
PS4_HOST=<console address> python3 $S push CUSA00900
```

Then:

1. Edit the new patch's `Note` in the XML so it names the right technique.
2. Add that technique to `gnmscale/CornerStretch.fx`: copy an existing one and change the two numbers to the new width and height (`848.0 / 1280.0`, `480.0 / 720.0`). Copy the file to the console and run **Compile effects** in GnmScale.
3. Turn the new patch on in the GoldHEN patch menu and restart the game.

`push` saves a backup of the file it replaces in `work/backup/`. Run the script with `--help` for the other commands (`pull`, `list`, `find`, `enable`, `disable`, `eboot`, `shots`).

## Troubleshooting

| What you see | Cause |
|---|---|
| Small picture in the top-left corner, grey around it | The GnmScale technique is off, or GnmScale is not active for the game. |
| Only the top-left part of the picture, enlarged | A CornerStretch technique is on without a matching low-resolution patch. |
| Picture stretched too much or too little | The technique does not match the patch size. |
| Nothing changes | The game is not the listed version, or it was not restarted after changing patches. |

## How it works

- The PS4 system does not accept screen buffers smaller than 1280×720. A game that asks for less closes at boot.
- A patch here lowers the game's internal render size and, where the game ties that size to its screen buffers, keeps only the buffers registered with the system at 1280×720.
- A game that copies its picture to the screen without scaling then shows it in the top-left corner. `CornerStretch.fx` runs on the finished frame and enlarges that corner to the whole screen.
- A game with a resolution scale of its own (Red Dead Redemption 2) keeps its 1080p screen buffers and scales only the 3D scene. The patch turns that scale on, and the game stretches the scene itself.

Where the whole frame is stretched, the interface is low resolution too. Where the game scales only the scene, the interface stays sharp.

## Credits

- Low-resolution patches by GOku99, built on existing patches and research whose authors are named in each game's guide.
- All other patches in the XML files come unchanged from the GoldHEN patch database and keep their original authors.
- GnmScale is a separate project by its own author.

---

# Español

[English](#ps4-low-resolution-patches) · **Español**

Parches de GoldHEN para que los juegos de PS4 rendericen por debajo de su resolución habitual, para un FPS más estable y controlar la temperatura de la consola: menos píxeles que dibujar es menos trabajo para la GPU.

Algunos juegos solo pueden bajar de 720p con ayuda. Para esos, un pequeño efecto de GnmScale incluido en este repositorio estira la imagen a pantalla completa. Otros tienen su propia escala de resolución y no necesitan nada más.

![Bloodborne renderizando a 640x360, estirado a pantalla completa, 60 FPS](games/bloodborne/screenshots/05-gameplay-360p.jpg)

## Juegos soportados

| Juego | Title ID | Versión | Tamaños de render | Necesita GnmScale | Estado | Guía |
|---|---|---|---|---|---|---|
| Bloodborne | `CUSA00900` | 1.09 | 960×540, 640×360 | sí | probado en consola | [games/bloodborne](games/bloodborne/README.md#español) |
| Red Dead Redemption 2 | `CUSA08519` | 1.32 | 1440×810, 1280×720, 960×540, 640×360 | no | 540p y 360p probados en consola | [games/red-dead-redemption-2](games/red-dead-redemption-2/README.md#español) |

El archivo de Red Dead Redemption 2 también trae un desbloqueo de FPS y parches que fuerzan hacia abajo los ajustes gráficos del juego; su guía indica cuáles están probados.

Un parche solo funciona en la versión exacta del juego que aparece en la tabla, porque cambia direcciones fijas del ejecutable de esa versión.

## Qué hay en este repositorio

| Ruta | Qué es |
|---|---|
| `games/<juego>/` | Una carpeta por juego: el archivo de parches de GoldHEN (`<TITLE_ID>.xml`), una guía con capturas y las notas propias de ese juego. |
| `gnmscale/CornerStretch.fx` | Efecto de GnmScale compartido que estira la esquina superior izquierda del fotograma a toda la pantalla. |
| `skills/ps4-patches/` | Una skill de Claude Code y un script de ayuda para crear tus propios parches. Mira [Crea tus propias resoluciones](#crea-tus-propias-resoluciones). |

## Requisitos

- Una PS4 con **GoldHEN** y los parches de juegos activados.
- El juego con el title ID y la versión que aparecen en la tabla.
- Para los juegos marcados con "Necesita GnmScale": el plugin **GnmScale** y su app instalados en la consola.
- Una forma de copiar archivos a la consola, como el servidor FTP de GoldHEN (puerto 2121).

## Instalación

1. Copia el `<TITLE_ID>.xml` del juego a `/data/GoldHEN/patches/xml/` en la consola, reemplazando el archivo del mismo nombre.
2. Si el juego necesita GnmScale, copia `gnmscale/CornerStretch.fx` a `/data/GnmScale/reshade/Shaders/`. Se hace una sola vez; el mismo archivo sirve para todos los juegos.

Cada archivo de parches es el original de la base de datos de parches de GoldHEN con los parches de baja resolución añadidos, así que los demás parches del juego siguen funcionando.

Si actualizas los parches desde el menú de GoldHEN, los XML se reemplazan por los originales. Vuelve a copiar los archivos de este repositorio después.

## Uso

1. Sobre el icono del juego pulsa OPTIONS, abre el menú de parches de GoldHEN y activa **un solo** parche de resolución.
2. Si el nombre del parche dice que necesita el estirado de GnmScale (solo en los juegos marcados con "Necesita GnmScale"), abre la app de GnmScale, activa el plugin para el juego, activa **ReShade effects** y activa la técnica que indica la nota del parche.
3. Cierra y vuelve a abrir el juego. Los parches se cargan cuando el juego arranca.

La guía de cada juego muestra estos pasos con capturas.

## El efecto CornerStretch

Los juegos marcados con "Necesita GnmScale" dibujan una imagen pequeña en la esquina superior izquierda de una pantalla de 1280×720. Cada técnica amplía un tamaño de esquina a toda la pantalla:

| Técnica | Esquina que estira | Se usa con |
|---|---|---|
| `CornerStretch_960x540` | 960×540 de un fotograma de 1280×720 | parches de 540p |
| `CornerStretch_640x360` | 640×360 de un fotograma de 1280×720 | parches de 360p |

Activa solo la técnica que corresponde al parche. En GnmScale pon el modelo de escalado en *Off* para que el plugin no gaste GPU en nada más.

## Crea tus propias resoluciones

El repositorio incluye una skill de [Claude Code](https://claude.com/claude-code), `ps4-patches`, en la carpeta `skills/ps4-patches/`: `SKILL.md` es la guía y `scripts/ps4patch.py` es el script de ayuda. Reúne lo aprendido al hacer estos parches: el formato de los archivos de parches de GoldHEN, cómo funcionan los interruptores de encendido y apagado, las formas habituales en que los juegos guardan su resolución, el método usado aquí para bajar de 720p y cómo leer un cierre del juego. Con ella puedes pedir una resolución que no está en el repositorio, o empezar con un juego que todavía no está soportado.

### Con Claude Code

1. Clona el repositorio y ábrelo en Claude Code. La skill se carga sola mediante un enlace en la carpeta oculta `.claude/skills/`. Si el enlace no se conservó en tu sistema (puede pasar en Windows), copia `skills/ps4-patches/` dentro de `.claude/skills/`.
2. Activa el servidor FTP en GoldHEN y dile a Claude la dirección de la consola.
3. Pide lo que quieras, por ejemplo:
   - "Haz un parche de 480p para Bloodborne."
   - "¿Qué parches tengo activados en Bloodborne en mi consola?"
   - "Agrega un parche de 540p para *(juego)*, versión *(x.xx)*."
4. Reinicia el juego cuando te lo pida, y toma una captura con el botón SHARE si Claude pregunta qué se ve en pantalla. Claude descarga la captura de la consola por su cuenta.

Un tamaño nuevo para un juego soportado es rápido: es el mismo parche con otros números, más una técnica que le corresponda en `CornerStretch.fx`. Un juego nuevo lleva más tiempo. Claude necesita el juego abierto para descargar su ejecutable desde la consola, y varias rondas de reinicios y capturas; puede que algunos juegos no admitan un parche que funcione.

### Sin Claude Code

El script de ayuda funciona por sí solo (Python 3, sin paquetes adicionales). Para añadir 848×480 a Bloodborne a partir del parche de 540p:

```
S=skills/ps4-patches/scripts/ps4patch.py

python3 $S derive CUSA00900 \
    --from "Resolution Patch (540p, needs GnmScale stretch)" \
    --name "Resolution Patch (480p, needs GnmScale stretch)" \
    --res 848x480 -o games/bloodborne/CUSA00900.xml

python3 $S check CUSA00900
PS4_HOST=<dirección de la consola> python3 $S push CUSA00900
```

Después:

1. Edita la `Note` del parche nuevo en el XML para que nombre la técnica correcta.
2. Añade esa técnica a `gnmscale/CornerStretch.fx`: copia una existente y cambia los dos números por el ancho y el alto nuevos (`848.0 / 1280.0`, `480.0 / 720.0`). Copia el archivo a la consola y ejecuta **Compile effects** en GnmScale.
3. Activa el parche nuevo en el menú de parches de GoldHEN y reinicia el juego.

`push` guarda una copia del archivo que reemplaza en `work/backup/`. Ejecuta el script con `--help` para ver los demás comandos (`pull`, `list`, `find`, `enable`, `disable`, `eboot`, `shots`).

## Solución de problemas

| Lo que ves | Causa |
|---|---|
| Imagen pequeña en la esquina superior izquierda, con gris alrededor | La técnica de GnmScale está apagada, o GnmScale no está activo para el juego. |
| Solo la parte superior izquierda de la imagen, ampliada | Hay una técnica CornerStretch activada sin un parche de baja resolución que le corresponda. |
| Imagen estirada de más o de menos | La técnica no coincide con el tamaño del parche. |
| No cambia nada | El juego no es la versión indicada, o no se reinició después de cambiar los parches. |

## Cómo funciona

- El sistema de la PS4 no acepta buffers de pantalla más pequeños que 1280×720. Un juego que pide menos se cierra al arrancar.
- Un parche de este repositorio baja el tamaño de render interno del juego y, cuando el juego ata ese tamaño a sus buffers de pantalla, mantiene en 1280×720 solo los buffers que se registran en el sistema.
- Un juego que copia su imagen a la pantalla sin escalarla la muestra entonces en la esquina superior izquierda. `CornerStretch.fx` actúa sobre el fotograma terminado y amplía esa esquina a toda la pantalla.
- Un juego con escala de resolución propia (Red Dead Redemption 2) conserva sus buffers de pantalla de 1080p y escala solo la escena 3D. El parche activa esa escala y el juego estira la escena por su cuenta.

Donde se estira el fotograma completo, la interfaz también queda en baja resolución. Donde el juego escala solo la escena, la interfaz se mantiene nítida.

## Créditos

- Parches de baja resolución de GOku99, construidos sobre parches e investigación existentes cuyos autores se nombran en la guía de cada juego.
- El resto de los parches de los XML vienen sin cambios de la base de datos de parches de GoldHEN y conservan sus autores originales.
- GnmScale es un proyecto aparte, de su propio autor.
