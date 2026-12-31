# Documento de arquitectura de software

**Proyecto:** Felicitación de Nochevieja 2027

| Campo | Valor |
|---|---|
| Identificador | FN2027-DAS |
| Versión | 1.4 |
| Fecha | 31 de diciembre de 2026 |
| Requisitos de partida | [FN2027-SRS, versión 1.2](01-requisitos.md) |
| Norma de referencia | ISO/IEC/IEEE 42010:2022 |

**Historial de cambios**

| Versión | Fecha | Cambio |
|---|---|---|
| 0.1 | 30/12/2026 | Primera redacción |
| 1.0 | 30/12/2026 | Aprobación del promotor, sin cambios en el diseño |
| 1.1 | 30/12/2026 | Añade la carpeta `herramientas`; el diseño no cambia |
| 1.2 | 30/12/2026 | Concreta el formato de los dibujos pixelados |
| 1.3 | 30/12/2026 | Las cifras del año se comparten entre el cielo y la vista previa; el diseño no cambia |
| 1.4 | 31/12/2026 | Añade el módulo `sonido.js` y traslada el crédito de las estrellas a un archivo |

## 1. Introducción

Este documento explica cómo se construye la felicitación para cumplir sus
requisitos: qué partes tiene, cómo se comunican y por qué se eligió cada
solución. Su organización adapta la norma ISO/IEC/IEEE 42010:2022 al tamaño del
proyecto.

### 1.1 Interesados y preocupaciones

| Interesado | Le preocupa | Dónde se responde |
|---|---|---|
| Destinatario | Que abra rápido, funcione en su móvil y respete su privacidad | Secciones 4 y 7 |
| Promotor | Poder cambiar los textos y publicar sin sorpresas | Secciones 3, 5 y 6 |
| Desarrollador | Saber dónde va cada cosa y cómo probarla | Secciones 3, 4, 5 y 8 |

## 2. Visión general

La solución es un **generador de sitio estático**. Python hace una sola vez todo
el trabajo que no depende del jugador y el navegador recibe archivos listos.

```mermaid
flowchart LR
    subgraph gen["Al generar (Python)"]
        CFG[Configuración TOML] --> G[Generador]
        CAT[Catálogo de estrellas] --> G
        SPR[Dibujos pixelados JSON] --> G
        PLA[Plantilla, estilos y JavaScript] --> G
    end
    G --> D[Carpeta dist]
    D --> GH[GitHub Pages]
    subgraph uso["Al abrir el enlace"]
        GH --> NAV[Navegador del móvil]
        GH --> WA[Vista previa de WhatsApp]
    end
```

## 3. Vista de módulos

### 3.1 Estructura del repositorio

```text
FelicitacionNochevieja2027/
├── .github/workflows/       Comprobaciones y publicación
├── config/
│   └── felicitacion.toml    Textos, obstáculos, lugar y fecha
├── docs/                    Requisitos, arquitectura y manual
├── herramientas/            Preparación del catálogo de estrellas
├── src/felicitacion/
│   ├── __main__.py          Entrada del comando
│   ├── configuracion.py     Lectura y validación
│   ├── cielo.py             Cálculo del cielo
│   ├── vista_previa.py      Imagen para WhatsApp
│   ├── generador.py         Creación de la carpeta dist
│   ├── datos/               Estrellas y dibujos pixelados
│   ├── plantillas/          HTML
│   └── estaticos/           CSS y JavaScript
├── tests/                   Pruebas automáticas
├── pyproject.toml           Dependencias y herramientas
└── dist/                    Página generada, fuera de Git
```

### 3.2 Módulos de Python

| Módulo | Responsabilidad | Depende de |
|---|---|---|
| `configuracion` | Leer el TOML, validarlo y devolver objetos inmutables | Biblioteca estándar |
| `cielo` | Convertir el catálogo en estrellas situadas en el encuadre | Biblioteca estándar |
| `vista_previa` | Dibujar la imagen de 1200 × 630 píxeles | Pillow, `cielo` |
| `generador` | Coordinar los módulos y escribir los archivos | Jinja2 y los tres anteriores |
| `__main__` | Leer los argumentos y mostrar errores comprensibles | `generador` |

Las dependencias van en un solo sentido. `cielo` no lee la configuración ni
escribe archivos: recibe valores y devuelve valores.

### 3.3 Módulos de JavaScript

| Módulo | Responsabilidad |
|---|---|
| `principal.js` | Leer los datos, gestionar los estados y mover el bucle de animación |
| `partida.js` | Reglas del juego: avance, salto, choques y estrellas. No dibuja |
| `dibujo.js` | Pintar a Pichu, los obstáculos y el paisaje en el lienzo |
| `cielo.js` | Transición, estrellas y formación de «2027» |
| `fuegos.js` | Fuegos artificiales |
| `sonido.js` | Música, efectos y silencio, creados con el sintetizador del navegador |

## 4. Vista de ejecución

### 4.1 Estados de la página

```mermaid
stateDiagram-v2
    [*] --> Inicio
    Inicio --> Juego: Jugar
    Inicio --> Cielo: Saltar juego
    Juego --> Tropiezo: Choque
    Tropiezo --> Juego: Máximo 1,5 s
    Juego --> Transicion: Muro superado
    Juego --> Cielo: Saltar juego
    Tropiezo --> Cielo: Saltar juego
    Transicion --> Cielo: Máximo 4 s
    Cielo --> Final: 2027 formado
    Final --> Inicio: Volver a jugar
```

### 4.2 Garantía de llegar al final

El recorrido tiene una longitud fija. Un choque marca el obstáculo como superado,
muestra una frase y detiene a Pichu un tiempo limitado; no hay vidas ni un estado
de derrota. Con seis obstáculos, los tropiezos añaden como máximo 9 segundos.

El muro sigue la misma regla: si Pichu choca, lo supera después del tropiezo.

### 4.3 Bucle del juego

Las reglas avanzan en pasos fijos de 1/60 de segundo, separados del dibujo. Así,
la partida dura lo mismo en un móvil lento que en uno rápido y una prueba puede
simularla entera sin esperar.

Cuando la página pasa a segundo plano, la partida se detiene y continúa al volver.

## 5. Vista de datos

### 5.1 Configuración

`felicitacion.toml` es el único archivo que el promotor necesita editar.

| Sección | Contenido | Validación principal |
|---|---|---|
| `sitio` | Título, descripción y dirección pública | La dirección usa HTTPS |
| `textos` | Inicio, instrucciones y mensaje final | Ningún texto está vacío |
| `lugar` | Nombre, latitud y longitud | Las coordenadas están en rango |
| `momento` | Fecha y hora con su diferencia respecto a UTC | Incluye la zona horaria |
| `obstaculos` | Texto, dibujo y frase de tropiezo | Hay seis y el dibujo de cada uno existe |

### 5.2 Datos que recibe la página

El generador incluye un único bloque JSON dentro del HTML:

```json
{
  "textos": {"mensaje_final": "Feliz año nuevo 2027. Por mantener todo en pie."},
  "obstaculos": [{"texto": "Ensayo", "dibujo": "libretos", "frase": "..."}],
  "dibujos": {"paleta": {"h": "#5b3418"}, "imagenes": {"taza": ["..ll.."]}, "cifras": [[".###."]]},
  "cielo": [{"x": 0.0, "y": 0.12, "magnitud": 0.5}]
}
```

`x` e `y` son posiciones ya proyectadas, con el centro del encuadre en el origen.
El navegador solo las escala al tamaño de la pantalla.

Cada dibujo es una lista de filas de texto: una letra es un píxel de la paleta y
el punto, un píxel transparente. `cifras` contiene los números del 0 al 9, que
usan tanto el cielo de la página como la imagen de vista previa.

### 5.3 Cálculo del cielo

1. Leer de cada estrella su ascensión recta, declinación y magnitud para la época
   J2000.
2. Corregir la precesión hasta la fecha elegida.
3. Obtener el tiempo sidéreo de Parla a partir de la hora UTC y la longitud.
4. Calcular la altura y el acimut de cada estrella.
5. Descartar las que están bajo el horizonte, fuera del encuadre o son demasiado
   débiles.
6. Proyectar las restantes con una proyección estereográfica orientada al sur, que
   conserva la forma de las constelaciones.

No se corrigen el movimiento propio, la nutación, la aberración ni la refracción.
Se espera que su efecto en las estrellas del encuadre quede muy por debajo del
margen de 0,5° fijado en los requisitos; la tarea T4 lo comprobará con una fuente
independiente.

## 6. Vista de despliegue

```mermaid
flowchart TD
    F[feature/*] -->|Pull request| V{ruff y pytest}
    V -->|Correcto| DEV[develop]
    DEV --> R[release/1.0.0]
    R -->|Autorización de José Luis| M[master]
    M --> P[Generar y publicar]
    P --> PAG[GitHub Pages]
```

- **Comprobaciones:** se ejecutan en cada pull request.
- **Publicación:** `publicar.yml` genera la página y la publica cada vez que cambia
  `master`, lo que exige la autorización de José Luis.
- **Dirección:**
  `https://jltoledano.github.io/FelicitacionNochevieja2027/`. Como la página no
  está en la raíz del dominio, sus archivos se enlazan con rutas relativas. La
  imagen de vista previa necesita una dirección absoluta, que sale de la
  configuración.

## 7. Aspectos transversales

| Aspecto | Solución |
|---|---|
| Rendimiento | Dibujos definidos como datos, fuentes del sistema y ningún framework |
| Privacidad | Sin cookies, almacenamiento, seguimiento ni recursos de otros dominios |
| Seguridad | Textos escapados al generar el HTML y política de contenido que bloquea orígenes externos |
| Accesibilidad | Botones y mensaje final en HTML, no dibujados en el lienzo; destellos limitados; respeto de la opción de reducir el movimiento |
| Sonido | Sin archivos de audio; empieza al pulsar un botón, se puede silenciar y, si falla, el juego continúa |
| Licencias | `estaticos/creditos.txt`, enlazado desde la cabecera de la página, cita el catálogo de estrellas |
| Errores | El generador indica el campo incorrecto y no sustituye la última página válida |

## 8. Estrategia de pruebas

| Nivel | Qué comprueba | Herramienta |
|---|---|---|
| Estilo | Cumplimiento de PEP 8 | ruff |
| Unidad | Configuración, cielo, imagen y generador | pytest |
| Navegador | Recorridos completos, reglas de la partida, tamaño de pantalla y peticiones de red | pytest con Playwright |
| Manual | Fluidez, aspecto y lectura en móviles reales | Lista de comprobación de la T9 |

Playwright se maneja desde Python, por lo que no hace falta instalar Node.js. Sus
motores se aproximan a Chrome y Safari, pero no sustituyen la prueba en un Android
y un iPhone reales.

## 9. Decisiones de arquitectura

| ID | Decisión | Motivo | Alternativa descartada |
|---|---|---|---|
| DA-01 | Generar una página estática | Todos reciben lo mismo; es gratuito y no hay servidor que pueda fallar en Nochevieja | Servidor Flask o FastAPI |
| DA-02 | Hacer el juego en JavaScript | Carga rápido en el móvil | Python en el navegador, que obliga a descargar su intérprete |
| DA-03 | No usar un framework de JavaScript | El juego es pequeño y debe pesar menos de 1 MB | Phaser u otra biblioteca |
| DA-04 | Calcular el cielo con fórmulas propias | Bastan para la precisión pedida y evitan dependencias pesadas | Astropy o Skyfield |
| DA-05 | Guardar los dibujos pixelados como datos JSON | Python y JavaScript dibujan al mismo Pichu | Imágenes separadas para cada uso |
| DA-06 | Configurar en TOML | Se lee con facilidad, admite comentarios y Python lo incluye | JSON o YAML |
| DA-07 | No guardar `dist` en Git | Evita publicar archivos que no coincidan con el código | Subir la página generada a mano |

## 10. Riesgos

| Riesgo | Efecto | Respuesta |
|---|---|---|
| Falta de tiempo antes de medianoche | No se publica | Aplazar primero los requisitos deseables: RF-19 y RU-05 |
| WhatsApp guarda una vista previa antigua | Imagen o texto desactualizados | Compartir el enlace en el grupo solo después de probarlo en un chat propio |
| La licencia del catálogo no sirve | No se puede publicar el cielo | Confirmarla al empezar la T4, antes de programar |
| Animación lenta en móviles antiguos | Juego incómodo | Limitar la resolución del lienzo y el número de partículas |
| Fallo tras publicar | Enlace roto en los grupos | Corregir en una rama `hotfix/*`, con autorización para integrarla en `master` |

## 11. Trazabilidad con los requisitos

| Elemento | Requisitos |
|---|---|
| `configuracion` y `felicitacion.toml` | RF-06, RF-17, RF-22, RF-23, RU-01 |
| `cielo` y catálogo | RF-13, RF-14, RF-15, RD-01, RD-02 |
| `vista_previa` | RF-20 |
| `generador` y `__main__` | RF-21, RC-01, RC-03 |
| `principal.js` y plantilla | RF-02, RF-03, RF-11, RF-17, RF-19, RU-02, RU-03, RU-06 |
| `partida.js` | RF-05, RF-06, RF-07, RF-08, RF-09, RF-10, RR-03 |
| `dibujo.js` y dibujos pixelados | RF-04, RF-06, RF-07, RR-01, RR-04 |
| `cielo.js` | RF-12, RF-14, RF-16, RU-05 |
| `fuegos.js` | RF-18, RU-04, RU-05 |
| `sonido.js` | RF-24, RF-25, RF-26 |
| GitHub Pages | RF-01, RR-02, RI-02 |
| Pruebas y comprobaciones automáticas | RC-02, RA-04, RI-01 |
| GitFlow y documentación | RC-04, RC-05, RC-06 |
| Diseño sin seguimiento ni recursos externos | RA-01, RA-02, RA-03 |

## 12. Aprobación

| Nombre | Función | Decisión | Fecha |
|---|---|---|---|
| José Luis | Promotor | Aprobado | 30/12/2026 |
