# Manual de usuario

**Proyecto:** Felicitación de Nochevieja 2027

| Campo | Valor |
|---|---|
| Identificador | FN2027-MU |
| Versión | 1.1 |
| Fecha | 31 de diciembre de 2026 |
| Versión del programa | 1.0.0 |

**Historial de cambios**

| Versión | Fecha | Cambio |
|---|---|---|
| 0.1 | 30/12/2026 | Primera redacción |
| 1.0 | 30/12/2026 | Aprobación del promotor, sin cambios en el contenido |
| 1.1 | 31/12/2026 | Explica el sonido y la publicación |

Este manual tiene dos partes:

- **[Parte 1](#parte-1-abrir-la-felicitación):** para quien recibe el enlace.
- **[Parte 2](#parte-2-cambiar-y-compartir-la-felicitación):** para el promotor o
  quien quiera cambiar la felicitación y compartirla.

## Parte 1. Abrir la felicitación

### 1.1 ¿Qué hace falta?

Un móvil, una tableta o un ordenador con conexión a internet y el navegador
actualizado. No hay que instalar nada, registrarse ni dar ningún dato.

### 1.2 Pantallas

![Pantalla de inicio, tropiezo de Pichu durante el juego y mensaje final](imagenes/pantallas.png)

1. **Inicio.** Pulsa «Jugar» para empezar.
2. **Juego.** Pichu corre solo. Salta para esquivar los obstáculos y recoger
   estrellas. Arriba se ve cuántas llevas.
3. **Final.** Pichu sale volando, el cielo de Parla ocupa la pantalla y aparece
   la felicitación.

Todo el flujo dura menos de un minuto.

### 1.3 Cómo se salta

| Dispositivo | Acción |
|---|---|
| Móvil o tableta | Tocar la pantalla |
| Ordenador, con ratón | Hacer clic en el juego |
| Ordenador, con teclado | Pulsar la barra espaciadora o la flecha arriba |

**No se puede perder.** Si Pichu choca, tropieza, dice una frase y sigue
corriendo. También se llega al final sin saltar ni una vez.

### 1.4 Botones

| Botón | Qué hace |
|---|---|
| «Jugar» | Empieza la partida |
| «Saltar juego» | Va directamente al cielo y al mensaje |
| «Volver a jugar» | Regresa a la pantalla de inicio |
| Altavoz | Silencia o reactiva la música y los efectos |

El sonido empieza al pulsar «Jugar» o «Saltar juego», nunca al abrir el enlace.

### 1.5 El cielo del final

Las estrellas blancas están donde se verían desde Parla, mirando al sur, a las
00:00 del 1 de enero de 2027. En el centro está Orión: sus tres estrellas en fila
son el cinturón. Las estrellas doradas que forman «2027» son un adorno.

### 1.6 Accesibilidad y privacidad

- Si el dispositivo tiene activada la opción de reducir el movimiento, la
  transición y los fuegos artificiales son más suaves.
- Los lectores de pantalla pueden leer el mensaje final.
- Se puede jugar sin sonido: todo lo importante aparece también en la pantalla.
- La página no usa cookies ni recoge datos de quien la abre. GitHub, que la
  aloja, puede registrar la dirección IP de las visitas por seguridad.

### 1.7 Si algo no funciona

| Problema | Solución |
|---|---|
| La pantalla se queda en blanco u oscura | Recarga la página y comprueba la conexión |
| Sigue sin verse | Copia el enlace y ábrelo en Chrome o Safari, actualizados |
| No se oye nada | Sube el volumen, comprueba que el altavoz no esté tachado y desactiva el modo silencio del móvil |
| El juego va a tirones | Cierra otras aplicaciones o pulsa «Saltar juego» |
| La barra espaciadora no salta | Haz clic una vez en el juego y vuelve a probar |

## Parte 2. Cambiar y compartir la felicitación

### 2.1 Preparar el ordenador

Solo hay que hacerlo una vez. Hace falta
[Python](https://www.python.org/downloads/) 3.13 o posterior. Abre PowerShell en
la carpeta del proyecto y ejecuta:

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install -e .
```

Si la ruta de la carpeta es muy larga, la instalación puede fallar. En ese caso,
mueve el proyecto a una carpeta con una ruta más corta, como
`C:\Proyectos\FelicitacionNochevieja2027`.

### 2.2 Cambiar el contenido

Todo se cambia en un solo archivo:
[`config/felicitacion.toml`](../config/felicitacion.toml). Ábrelo con cualquier
editor de texto, cambia lo que hay entre comillas y guárdalo.

| Campo | Qué cambia |
|---|---|
| `sitio.titulo` | Nombre de la pestaña y título de la vista previa |
| `sitio.descripcion` | Texto de la vista previa |
| `sitio.url` | Dirección pública de la página. Debe empezar por `https://` |
| `textos.inicio` | Título de la pantalla de inicio |
| `textos.instrucciones` | Indicación para saltar |
| `textos.mensaje_final` | Mensaje de la felicitación |
| `lugar.nombre` | Lugar que se cita bajo el mensaje |
| `lugar.latitud`, `lugar.longitud` | Coordenadas del lugar, en grados. Al oeste de Greenwich, la longitud es negativa |
| `momento.fecha` | Fecha y hora del cielo, con su diferencia respecto a UTC |
| `obstaculos` | Los seis obstáculos, en orden de aparición |

Cada obstáculo tiene tres campos:

- `texto`: el nombre que se ve en el juego.
- `dibujo`: uno de estos: `libretos`, `mancuerna`, `taza`, `papeles`, `mascaras`
  o `muro`.
- `frase`: lo que dice Pichu al tropezar.

Debe haber siempre seis obstáculos. Deja `muro` para el último, porque es el
grande que cierra la partida.

**Para otro año:** al cambiar `momento.fecha`, también cambian el número que
forman las estrellas y el de la imagen de la vista previa. Los textos que
mencionan el año hay que cambiarlos a mano.

### 2.3 Generar la página

```powershell
.\.venv\Scripts\python.exe -m felicitacion
```

Si todo va bien, se muestra `Página generada en` y la ruta de la carpeta `dist`,
que contiene la página completa. Esa carpeta se reemplaza cada vez: no guardes en
ella nada propio.

### 2.4 Verla en el ordenador

La página no funciona si se abre `index.html` con doble clic. Ejecuta:

```powershell
.\.venv\Scripts\python.exe -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Abre <http://127.0.0.1:8000/> en el navegador. Esa dirección solo funciona en tu
ordenador. Para terminar, pulsa `Ctrl` + `C` en PowerShell. Hazlo también antes de
volver a generar la página, porque Windows puede bloquear la carpeta `dist`.

### 2.5 Mensajes de error

Si algo está mal, la página anterior se conserva y se indica qué hay que corregir.

| Mensaje | Qué hacer |
|---|---|
| `no es un TOML válido` | Revisa la línea indicada (`line`): suele faltar una comilla o un corchete, o hay una coma decimal en lugar de un punto |
| `debe ser un texto no vacío` | Escribe un texto entre comillas en ese campo |
| `debe ser una dirección que empiece por https://` | Corrige `sitio.url` |
| `debe ser un número entre` | Corrige la coordenada: está fuera de rango o entre comillas |
| `debe incluir fecha, hora y diferencia con UTC` | Copia el formato `2027-01-01T00:00:00+01:00` |
| `debe haber exactamente 6` | Añade o quita obstáculos hasta que haya seis |
| `debe ser uno de estos` | Usa uno de los dibujos de la lista |
| `no se puede leer el archivo` | Abre PowerShell en la carpeta del proyecto |
| `contiene archivos que no creó este programa` | Elige otra carpeta con `--salida` o vacía esa a mano |
| `No se pudo generar la página` con acceso denegado | Cierra el servidor del apartado 2.4 y repite |

### 2.6 Publicar los cambios

La página pública se crea a partir de la rama `master`. Un cambio llega a ella
solo con la autorización expresa del promotor, como explica la
[forma de trabajo](../CONTRIBUTING.md).

Cuando `master` cambia, GitHub genera la página y la publica en
<https://jltoledano.github.io/FelicitacionNochevieja2027/>. Suele tardar un par de
minutos. El resultado se ve en la pestaña «Actions» del repositorio, en el
proceso «Publicar».

### 2.7 Compartirla en WhatsApp

![Pichu salta de noche entre una taza y unas máscaras de teatro, bajo un 2027 dorado](imagenes/vista-previa.png)

1. Abre el enlace en tu móvil y comprueba que llega al mensaje final.
2. Pégalo en un chat contigo mismo y espera a que aparezca la vista previa antes
   de enviarlo.
3. Si la imagen y los textos son correctos, compártelo en los grupos.

El enlace es el mismo para todo el mundo. WhatsApp decide cómo muestra la vista
previa y puede conservar una antigua durante un tiempo, aunque la página ya haya
cambiado. Por eso conviene probarla antes de enviarla a los grupos.
