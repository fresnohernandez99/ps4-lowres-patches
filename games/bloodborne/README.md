# Bloodborne

**English** · [Español](#español) · [Back to the game list](../../README.md)

Renders Bloodborne at 960×540 or 640×360 and stretches the picture to full screen with GnmScale.

![Bloodborne rendering at 640x360, stretched to full screen, 60 FPS](screenshots/05-gameplay-360p.jpg)

| | |
|---|---|
| Title ID | `CUSA00900` |
| Version | 1.09 |
| Patch file | `CUSA00900.xml` |
| Needs GnmScale | yes, with `CornerStretch.fx` from the repository's `gnmscale` folder |
| Status | tested on console |

The file also lists the other regional IDs (`CUSA00207`, `CUSA03173`, `CUSA00208`, `CUSA01363`). Copying it under one of those names should work for that region on version 1.09, but only `CUSA00900` has been tested.

## Install

1. Copy `CUSA00900.xml` to `/data/GoldHEN/patches/xml/CUSA00900.xml` on the console, replacing the existing file.
2. Copy `gnmscale/CornerStretch.fx` from the repository root to `/data/GnmScale/reshade/Shaders/CornerStretch.fx`.

## Use

### 1. Pick a resolution in the GoldHEN patch menu

On the Bloodborne icon press OPTIONS and open the patch menu. Turn on **one** resolution patch and leave the other two off.

![GoldHEN patch menu with the 360p patch on and the 720p and 540p patches off](screenshots/01-goldhen-patch-menu.jpg)

| Patch | Render size | Needs GnmScale |
|---|---|---|
| Resolution Patch (720p) | 1280×720 | no |
| Resolution Patch (540p, needs GnmScale stretch) | 960×540 | yes |
| Resolution Patch (360p, needs GnmScale stretch) | 640×360 | yes |

### 2. Set up Bloodborne in GnmScale

Open the GnmScale app, select Bloodborne and make the plugin active for it. On the **Upscaling** tab set **Model** to *Off*, so the plugin does not spend GPU time on upscaling.

![GnmScale Upscaling tab with the model set to Off](screenshots/02-gnmscale-upscaling-off.jpg)

On the **ReShade** tab:

1. Turn **ReShade effects** on.
2. Check that **Installed effects** shows 1 effect and 2 techniques. If it does not, run **Compile effects**.
3. Turn on the technique that matches the patch: `CornerStretch_640x360` for 360p, `CornerStretch_960x540` for 540p. Leave the other one off.
4. Save.

![GnmScale ReShade tab with the CornerStretch_640x360 technique on](screenshots/03-gnmscale-reshade-technique.jpg)

### 3. Start the game

Patches load when the game boots, so close and reopen it after any change. The picture should fill the screen.

![Title screen at 640x360 render, full screen](screenshots/04-title-screen-360p.jpg)

![Gameplay at 640x360 render, full screen, 60 FPS](screenshots/06-gameplay-360p.jpg)

To go back to normal: turn **Resolution Patch (720p)** on, the low-resolution patch off, and the CornerStretch technique off.

## Notes for this game

- The patches keep the game's internal screen size small and change only the buffers registered with the system to 1280×720. The game copies its picture into them without scaling, so it lands in the top-left corner until GnmScale stretches it.
- The interface is stretched with the rest of the frame, so it is low resolution too.
- The 60 FPS and 30 FPS patches in the same file are independent of the resolution patches and can be combined with any of them.

![Without the stretch the 3D picture sits in the top-left corner](screenshots/07-corner-without-stretch.jpg)

*Without the stretch: the 640×360 picture sits in the top-left corner of the 720p screen. This capture is from an earlier test build in which the interface was still drawn full screen; with the final patches the interface is in the corner too.*

## Credits

- The low-resolution patches are by GOku99. They are built on the 720p resolution patch by Lance McDonald (manfightdragon).
- All other patches in the file come unchanged from the GoldHEN patch database and keep their original authors (Lance McDonald, illusion and others).

---

# Español

[English](#bloodborne) · **Español** · [Volver a la lista de juegos](../../README.md#español)

Renderiza Bloodborne a 960×540 o 640×360 y estira la imagen a pantalla completa con GnmScale.

![Bloodborne renderizando a 640x360, estirado a pantalla completa, 60 FPS](screenshots/05-gameplay-360p.jpg)

| | |
|---|---|
| Title ID | `CUSA00900` |
| Versión | 1.09 |
| Archivo de parches | `CUSA00900.xml` |
| Necesita GnmScale | sí, con `CornerStretch.fx` de la carpeta `gnmscale` del repositorio |
| Estado | probado en consola |

El archivo también incluye los IDs de otras regiones (`CUSA00207`, `CUSA03173`, `CUSA00208`, `CUSA01363`). Copiarlo con uno de esos nombres debería funcionar para esa región en la versión 1.09, pero solo se ha probado con `CUSA00900`.

## Instalación

1. Copia `CUSA00900.xml` a `/data/GoldHEN/patches/xml/CUSA00900.xml` en la consola, reemplazando el archivo que ya existe.
2. Copia `gnmscale/CornerStretch.fx`, que está en la raíz del repositorio, a `/data/GnmScale/reshade/Shaders/CornerStretch.fx`.

## Uso

### 1. Elige una resolución en el menú de parches de GoldHEN

Sobre el icono de Bloodborne pulsa OPTIONS y abre el menú de parches. Activa **un solo** parche de resolución y deja los otros dos apagados.

![Menú de parches de GoldHEN con el parche de 360p activado y los de 720p y 540p apagados](screenshots/01-goldhen-patch-menu.jpg)

| Parche | Tamaño de render | Necesita GnmScale |
|---|---|---|
| Resolution Patch (720p) | 1280×720 | no |
| Resolution Patch (540p, needs GnmScale stretch) | 960×540 | sí |
| Resolution Patch (360p, needs GnmScale stretch) | 640×360 | sí |

### 2. Configura Bloodborne en GnmScale

Abre la app de GnmScale, selecciona Bloodborne y activa el plugin para ese juego. En la pestaña **Upscaling** pon **Model** en *Off*, para que el plugin no gaste GPU en escalado.

![Pestaña Upscaling de GnmScale con el modelo en Off](screenshots/02-gnmscale-upscaling-off.jpg)

En la pestaña **ReShade**:

1. Activa **ReShade effects**.
2. Comprueba que **Installed effects** muestre 1 efecto y 2 técnicas. Si no, ejecuta **Compile effects**.
3. Activa la técnica que corresponde al parche: `CornerStretch_640x360` para 360p, `CornerStretch_960x540` para 540p. Deja la otra apagada.
4. Guarda.

![Pestaña ReShade de GnmScale con la técnica CornerStretch_640x360 activada](screenshots/03-gnmscale-reshade-technique.jpg)

### 3. Inicia el juego

Los parches se cargan cuando el juego arranca, así que ciérralo y ábrelo de nuevo después de cualquier cambio. La imagen debe llenar la pantalla.

![Pantalla de título renderizada a 640x360, a pantalla completa](screenshots/04-title-screen-360p.jpg)

![Juego renderizado a 640x360, a pantalla completa, 60 FPS](screenshots/06-gameplay-360p.jpg)

Para volver a lo normal: activa **Resolution Patch (720p)**, apaga el parche de baja resolución y apaga la técnica CornerStretch.

## Notas de este juego

- Los parches mantienen pequeño el tamaño de pantalla interno del juego y cambian a 1280×720 solo los buffers que se registran en el sistema. El juego copia su imagen a esos buffers sin escalarla, por eso queda en la esquina superior izquierda hasta que GnmScale la estira.
- La interfaz se estira con el resto del fotograma, así que también queda en baja resolución.
- Los parches de 60 FPS y 30 FPS del mismo archivo son independientes de los de resolución y se pueden combinar con cualquiera de ellos.

![Sin el estirado, la imagen 3D queda en la esquina superior izquierda](screenshots/07-corner-without-stretch.jpg)

*Sin el estirado: la imagen de 640×360 queda en la esquina superior izquierda de la pantalla de 720p. Esta captura es de una versión de prueba anterior en la que la interfaz todavía se dibujaba a pantalla completa; con los parches finales la interfaz también queda en la esquina.*

## Créditos

- Los parches de baja resolución son de GOku99. Están construidos sobre el parche de resolución 720p de Lance McDonald (manfightdragon).
- El resto de los parches del archivo vienen sin cambios de la base de datos de parches de GoldHEN y conservan sus autores originales (Lance McDonald, illusion y otros).
