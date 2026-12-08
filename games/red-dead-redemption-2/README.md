# Red Dead Redemption 2

**English** · [Español](#español) · [Back to the game list](../../README.md)

Renders Red Dead Redemption 2 at 1440×810, 1280×720, 960×540 or 640×360 using the game's own resolution scale, which stretches the picture to full screen by itself. No GnmScale needed. The file also unlocks the frame rate and adds patches that force the game's graphics settings down.

![Red Dead Redemption 2 rendering at 960x540, full screen, 47 FPS](screenshots/01-gameplay-540p.jpg)

| | |
|---|---|
| Title ID | `CUSA08519` |
| Version | 1.32 |
| Patch file | `CUSA08519.xml` |
| Needs GnmScale | no |
| Status | resolution and frame rate tested on console; settings patches partly tested |

The file also lists the other regional IDs (`CUSA03041`, `CUSA08568`). Copying it under one of those names should work for that region on version 1.32, but only `CUSA08519` has been tested.

## Install

Copy `CUSA08519.xml` to `/data/GoldHEN/patches/xml/CUSA08519.xml` on the console, replacing the existing file.

## Use

On the game icon press OPTIONS and open the GoldHEN patch menu. Patches load when the game boots, so close and reopen the game after any change.

The stock file only has patches for version 1.29, which the menu hides on 1.32. Everything below is for 1.32.

### Resolution

Turn on **one** resolution patch.

| Patch | Render size | Status |
|---|---|---|
| Resolution Patch (810p) | 1440×810 | not tested |
| Resolution Patch (720p) | 1280×720 | not tested in its final form |
| Resolution Patch (540p) | 960×540 | tested |
| Resolution Patch (360p, experimental) | 640×360 | tested |

The interface (map, prompts, subtitles) stays at full resolution; only the 3D scene is scaled.

![Cutscene at 960x540 render, full screen](screenshots/02-cutscene-540p.jpg)

### Frame rate

**Unlock FPS** removes the 30 fps cap. On a base PS4 the opening chapter then runs between about 35 and 56 fps. The console works harder with the cap removed, so leave this patch off if temperature matters more than frame rate.

### Graphics settings

These patches force settings the game inherited from its PC version. Turn on **Graphics Settings (Master Code, ENABLE FIRST)** and then any of the others; without the master code they do nothing.

| Patch | What it forces | Status |
|---|---|---|
| Disable Motion Blur | Motion blur off | on in the test, effect not confirmed |
| Disable Anti-Aliasing (TAA + FXAA) | Temporal AA lowest, FXAA off | confirmed |
| Disable Ambient Occlusion | SSAO lowest (off) | on in the test, effect not confirmed |
| Low Volumetrics (fog, clouds, light shafts) | Four volumetric settings to lowest | on in the test, no visible change |
| Low Shadows | Shadow settings to lowest, long and particle shadows off | confirmed |
| Low Reflections and Water | Reflection and water settings to lowest | on in the test, effect not confirmed |
| Low Lighting | Lighting settings to lowest | on in the test, effect not confirmed |
| Low Particles | Particle quality to lowest | on in the test, effect not confirmed |
| Low Surface Detail | Tessellation, parallax, decals, fur, trees, deep snow to lowest | probably working |
| Reduced Draw Detail (experimental) | Geometry scale 0.5, grass 0.3, water simulation lowest | on in the test, effect not confirmed |
| Minimum Draw Detail (experimental) | Geometry scale 0.25, grass 0 | not tested |
| Reduced Character and Vehicle Detail (experimental) | Character and vehicle detail bias −0.5 | not tested |
| Disable Damage Models | Damage models off | not tested |
| Disable Probe Relight Every Frame | Per-frame probe relighting off | not tested |
| Fewer Texture Upgrades Per Frame | One texture upgrade per frame | not tested |
| Checkerboard Rendering (experimental) | The game's checkerboard setting on | not tested |

"On in the test" means the patch was on and the game ran normally, but the screenshots taken could not show whether the setting changed anything. Some settings may already be at their lowest on the console.

Anti-aliasing on and off, same tree, 540p:

![Tree branches with anti-aliasing on: smooth lines](screenshots/04-anti-aliasing-on.jpg)

![The same branches with anti-aliasing off: broken, dotted lines](screenshots/05-anti-aliasing-off.jpg)

Gameplay with the first ten settings patches on:

![Gameplay at 540p with the settings patches on, 45 FPS](screenshots/06-gameplay-all-settings-patches.jpg)

### No Ambient Population (experimental)

Stops ambient people and animals from spawning; mission characters stay. It is a test of how much the population costs, not a way to play. Not tested.

## What to expect

Measured on a base PS4 in the opening chapter, with Unlock FPS on:

| Patches | Cutscene | Riding | CPU temperature |
|---|---|---|---|
| 540p | 35 to 40 fps | 45 to 47 fps | 82 to 84 °C |
| 540p and the first ten settings patches | 36 to 40 fps | 45 fps | 81 to 83 °C |

- Unlock FPS is what raises the frame rate above 30.
- 360p was no faster than 540p, and the settings patches changed the frame rate by 1 or 2 fps at most. In this part of the game the frame rate looks limited by the processor, not the graphics chip.
- Lowering resolution and settings lowered the temperature by about 1 °C.

## Notes for this game

- A resolution patch has three lines and needs all of them. With only the render size forced, the scene is drawn unscaled in the top-left corner:

![With only the render size forced, the scene sits in the top-left corner](screenshots/03-corner-without-live-setting.jpg)

- To go back to normal, turn every 1.32 patch off.
- Addresses and the full list of settings are in [NOTES.md](NOTES.md).

## Credits

- Patches for 1.32 are by GOku99.
- The location of the resolution scale setting and of the frame-rate unlock in 1.32 come from [armanate/rdr2-60fps-runtime-patcher](https://github.com/armanate/rdr2-60fps-runtime-patcher), which credits Jao for the 1.32 "Unlock FPS" patch and KurohaXR for the original tool.
- The two 1.29 patches in the file come unchanged from the GoldHEN patch database (illusion).

---

# Español

[English](#red-dead-redemption-2) · **Español** · [Volver a la lista de juegos](../../README.md#español)

Renderiza Red Dead Redemption 2 a 1440×810, 1280×720, 960×540 o 640×360 usando la escala de resolución del propio juego, que estira la imagen a pantalla completa por sí solo. No hace falta GnmScale. El archivo también desbloquea los FPS y añade parches que fuerzan hacia abajo los ajustes gráficos del juego.

![Red Dead Redemption 2 renderizando a 960x540, a pantalla completa, 47 FPS](screenshots/01-gameplay-540p.jpg)

| | |
|---|---|
| Title ID | `CUSA08519` |
| Versión | 1.32 |
| Archivo de parches | `CUSA08519.xml` |
| Necesita GnmScale | no |
| Estado | resolución y FPS probados en consola; parches de ajustes probados en parte |

El archivo también incluye los IDs de otras regiones (`CUSA03041`, `CUSA08568`). Copiarlo con uno de esos nombres debería funcionar para esa región en la versión 1.32, pero solo se ha probado con `CUSA08519`.

## Instalación

Copia `CUSA08519.xml` a `/data/GoldHEN/patches/xml/CUSA08519.xml` en la consola, reemplazando el archivo que ya existe.

## Uso

Sobre el icono del juego pulsa OPTIONS y abre el menú de parches de GoldHEN. Los parches se cargan cuando el juego arranca, así que ciérralo y ábrelo de nuevo después de cualquier cambio.

El archivo original solo trae parches para la versión 1.29, que el menú oculta en la 1.32. Todo lo que sigue es para la 1.32.

### Resolución

Activa **un solo** parche de resolución.

| Parche | Tamaño de render | Estado |
|---|---|---|
| Resolution Patch (810p) | 1440×810 | sin probar |
| Resolution Patch (720p) | 1280×720 | sin probar en su forma final |
| Resolution Patch (540p) | 960×540 | probado |
| Resolution Patch (360p, experimental) | 640×360 | probado |

La interfaz (mapa, avisos, subtítulos) se mantiene a resolución completa; solo se escala la escena 3D.

![Escena de video renderizada a 960x540, a pantalla completa](screenshots/02-cutscene-540p.jpg)

### FPS

**Unlock FPS** quita el límite de 30 fps. En una PS4 base el capítulo inicial corre entonces entre unos 35 y 56 fps. Sin el límite la consola trabaja más, así que deja este parche apagado si la temperatura importa más que los FPS.

### Ajustes gráficos

Estos parches fuerzan ajustes que el juego heredó de su versión de PC. Activa **Graphics Settings (Master Code, ENABLE FIRST)** y luego cualquiera de los demás; sin el master code no hacen nada.

| Parche | Qué fuerza | Estado |
|---|---|---|
| Disable Motion Blur | Desenfoque de movimiento apagado | activado en la prueba, efecto sin confirmar |
| Disable Anti-Aliasing (TAA + FXAA) | AA temporal al mínimo, FXAA apagado | confirmado |
| Disable Ambient Occlusion | SSAO al mínimo (apagado) | activado en la prueba, efecto sin confirmar |
| Low Volumetrics (fog, clouds, light shafts) | Cuatro ajustes volumétricos al mínimo | activado en la prueba, sin cambio visible |
| Low Shadows | Ajustes de sombras al mínimo, sombras largas y de partículas apagadas | confirmado |
| Low Reflections and Water | Ajustes de reflejos y agua al mínimo | activado en la prueba, efecto sin confirmar |
| Low Lighting | Ajustes de iluminación al mínimo | activado en la prueba, efecto sin confirmar |
| Low Particles | Calidad de partículas al mínimo | activado en la prueba, efecto sin confirmar |
| Low Surface Detail | Teselado, parallax, calcomanías, pelaje, árboles y nieve profunda al mínimo | probablemente funciona |
| Reduced Draw Detail (experimental) | Escala de geometría 0.5, hierba 0.3, simulación de agua al mínimo | activado en la prueba, efecto sin confirmar |
| Minimum Draw Detail (experimental) | Escala de geometría 0.25, hierba 0 | sin probar |
| Reduced Character and Vehicle Detail (experimental) | Sesgo de detalle de personajes y vehículos −0.5 | sin probar |
| Disable Damage Models | Modelos de daño apagados | sin probar |
| Disable Probe Relight Every Frame | Reiluminación de sondas por fotograma apagada | sin probar |
| Fewer Texture Upgrades Per Frame | Una mejora de textura por fotograma | sin probar |
| Checkerboard Rendering (experimental) | El ajuste de checkerboard del juego activado | sin probar |

"Activado en la prueba" significa que el parche estaba activado y el juego corrió con normalidad, pero las capturas tomadas no permiten ver si el ajuste cambió algo. Puede que algunos ajustes ya estén al mínimo en la consola.

Anti-aliasing activado y apagado, el mismo árbol, 540p:

![Ramas de un árbol con anti-aliasing: líneas suaves](screenshots/04-anti-aliasing-on.jpg)

![Las mismas ramas sin anti-aliasing: líneas cortadas, en puntos](screenshots/05-anti-aliasing-off.jpg)

Juego con los diez primeros parches de ajustes activados:

![Juego a 540p con los parches de ajustes activados, 45 FPS](screenshots/06-gameplay-all-settings-patches.jpg)

### No Ambient Population (experimental)

Impide que aparezcan personas y animales de ambiente; los personajes de las misiones se mantienen. Es una prueba de cuánto cuesta la población, no una forma de jugar. Sin probar.

## Qué esperar

Medido en una PS4 base en el capítulo inicial, con Unlock FPS activado:

| Parches | Escena de video | Cabalgando | Temperatura de la CPU |
|---|---|---|---|
| 540p | 35 a 40 fps | 45 a 47 fps | 82 a 84 °C |
| 540p y los diez primeros parches de ajustes | 36 a 40 fps | 45 fps | 81 a 83 °C |

- Unlock FPS es lo que sube los FPS por encima de 30.
- 360p no fue más rápido que 540p, y los parches de ajustes cambiaron los FPS en 1 o 2 como mucho. En esta parte del juego los FPS parecen limitados por el procesador, no por el chip gráfico.
- Bajar la resolución y los ajustes bajó la temperatura cerca de 1 °C.

## Notas de este juego

- Un parche de resolución tiene tres líneas y las necesita todas. Si solo se fuerza el tamaño de render, la escena se dibuja sin escalar en la esquina superior izquierda:

![Si solo se fuerza el tamaño de render, la escena queda en la esquina superior izquierda](screenshots/03-corner-without-live-setting.jpg)

- Para volver a lo normal, apaga todos los parches de la 1.32.
- Las direcciones y la lista completa de ajustes están en [NOTES.md](NOTES.md).

## Créditos

- Los parches para la 1.32 son de GOku99.
- La ubicación del ajuste de escala de resolución y del desbloqueo de FPS en la 1.32 vienen de [armanate/rdr2-60fps-runtime-patcher](https://github.com/armanate/rdr2-60fps-runtime-patcher), que acredita a Jao por el parche "Unlock FPS" de la 1.32 y a KurohaXR por la herramienta original.
- Los dos parches de la 1.29 del archivo vienen sin cambios de la base de datos de parches de GoldHEN (illusion).
