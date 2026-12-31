# Especificación de requisitos de software

**Proyecto:** Felicitación de Nochevieja 2027

| Campo | Valor |
|---|---|
| Identificador | FN2027-SRS |
| Versión | 1.2 |
| Fecha | 31 de diciembre de 2026 |
| Promotor | José Luis, «Pichu» |
| Norma de referencia | ISO/IEC/IEEE 29148:2018 |

**Historial de cambios**

| Versión | Fecha | Cambio |
|---|---|---|
| 0.1 | 30/12/2026 | Primera redacción |
| 1.0 | 30/12/2026 | Aprobación del promotor, sin cambios en los requisitos |
| 1.1 | 31/12/2026 | A petición del promotor, añade música y efectos de sonido (RF-24, RF-25 y RF-26) |
| 1.2 | 31/12/2026 | A petición del promotor, abrevia el texto del obstáculo OB-6 |

## 1. Introducción

### 1.1 Propósito

Este documento define qué debe hacer la felicitación y cómo se comprobará. Es
la referencia para el diseño, el desarrollo y la aceptación de la versión 1.0.0.
Su estructura adapta el esquema de especificación de requisitos de software de
la norma ISO/IEC/IEEE 29148:2018 al tamaño del proyecto.

### 1.2 Alcance

El producto es una página web para el móvil que se comparte con un único enlace
en grupos de WhatsApp. Quien la abre juega una partida corta con Pichu, llega al
cielo de Parla en la medianoche del 1 de enero de 2027 y recibe la felicitación.

Quedan fuera de la versión 1.0.0:

- mensajes o enlaces distintos para cada persona;
- botón para responder a José Luis;
- registro de usuarios, puntuaciones guardadas y estadísticas de visitas;
- aplicación instalable.

### 1.3 Perspectiva del producto

El sistema tiene dos partes:

- **Generador:** programa en Python que calcula el cielo, crea la imagen de vista
  previa y produce los archivos de la página.
- **Página:** archivos estáticos que ejecuta el navegador, sin servidor propio.

```mermaid
flowchart LR
    C[Configuración y catálogo de estrellas] --> G[Generador en Python]
    G --> P[Página estática]
    P --> H[GitHub Pages]
    H --> W[Enlace en WhatsApp]
    W --> N[Navegador del móvil]
```

### 1.4 Funciones del producto

```mermaid
flowchart LR
    I[Inicio] -->|Jugar| J[Juego]
    I -->|Saltar| S[Cielo de Parla]
    J -->|Superar el muro| T[Transición]
    J -->|Saltar| S
    T --> S
    S --> D[Las estrellas dibujan 2027]
    D --> M[Mensaje y fuegos artificiales]
```

### 1.5 Usuarios

| Usuario | Características | Necesidad |
|---|---|---|
| Destinatario | Miembro de un grupo de WhatsApp, de cualquier edad y sin experiencia previa en juegos | Entender la felicitación y llegar al final sin ayuda |
| Promotor | José Luis, con conocimientos de Python | Cambiar textos, generar la página y publicarla |

### 1.6 Limitaciones

- La fecha límite de publicación es el 31 de diciembre de 2026.
- El alojamiento gratuito en GitHub Pages requiere un repositorio público.
- WhatsApp decide cuándo y cómo muestra la vista previa de un enlace.

### 1.7 Supuestos y dependencias

- El destinatario tiene conexión a internet y un navegador actualizado.
- GitHub Pages está disponible durante la Nochevieja.
- Existe un catálogo de estrellas cuya licencia permite usarlo en el proyecto.

### 1.8 Definiciones

| Término | Significado |
|---|---|
| Magnitud | Brillo aparente de una estrella; cuanto menor es el número, más brilla |
| Open Graph | Etiquetas de una página que describen su vista previa al compartirla |
| Página estática | Página formada por archivos ya generados, sin programa en el servidor |
| PEP 8 | Guía de estilo oficial del código Python |

## 2. Referencias

- ISO/IEC/IEEE 29148:2018, *Systems and software engineering. Life cycle
  processes. Requirements engineering*.
- PEP 8, *Style Guide for Python Code*: <https://peps.python.org/pep-0008/>
- WCAG 2.2, *Web Content Accessibility Guidelines*: <https://www.w3.org/TR/WCAG22/>
- The Open Graph protocol: <https://ogp.me/>

## 3. Requisitos

Convenciones de las tablas:

- **Prioridad:** *Obligatorio* (sin él no se publica) o *Deseable* (puede
  aplazarse).
- **Origen:** *P*, pedido por el promotor; *D*, propuesto durante el análisis y
  sujeto a su aprobación.
- **Verificación:** *I*, inspección; *A*, análisis; *D*, demostración; *P*, prueba.

### 3.1 Requisitos funcionales

#### 3.1.1 Acceso e inicio

| ID | Requisito | Prioridad | Origen | Verif. |
|---|---|---|---|---|
| RF-01 | El sistema debe ofrecer la misma felicitación a todos los destinatarios mediante un único enlace. | Obligatorio | P | D |
| RF-02 | La pantalla de inicio debe mostrar a Pichu, el objetivo del juego, la instrucción para saltar y los controles «Jugar» y «Saltar juego». | Obligatorio | D | D |
| RF-03 | El juego debe poder manejarse tocando la pantalla, con el ratón o con la barra espaciadora. | Obligatorio | D | D |

#### 3.1.2 Juego

| ID | Requisito | Prioridad | Origen | Verif. |
|---|---|---|---|---|
| RF-04 | Pichu debe tener el pelo largo, caído, rizado y castaño, y llevar gafas y ropa cómoda. | Obligatorio | P | I |
| RF-05 | Pichu debe avanzar solo y saltar cuando el jugador lo indique. | Obligatorio | D | D |
| RF-06 | Cada partida debe incluir los seis obstáculos de la tabla 1, identificados con su texto. | Obligatorio | P | P |
| RF-07 | El obstáculo OB-6 debe ser el último y el de mayor tamaño. | Obligatorio | D | P |
| RF-08 | Tras un choque, Pichu debe tropezar, mostrar una frase de humor y continuar en un máximo de 1,5 segundos. | Obligatorio | D | P |
| RF-09 | La partida debe llegar siempre al final, aunque el jugador no salte ningún obstáculo. | Obligatorio | D | P |
| RF-10 | El jugador debe poder recoger estrellas y ver cuántas lleva. | Obligatorio | D | D |
| RF-11 | El control «Saltar juego» debe estar disponible durante toda la partida y llevar directamente al cielo. | Obligatorio | D | D |

**Tabla 1. Obstáculos**

| ID | Texto | Representación propuesta |
|---|---|---|
| OB-1 | Ensayo | Montón de libretos de teatro |
| OB-2 | Entreno | Mancuerna de gimnasio |
| OB-3 | Café | Taza gigante humeante |
| OB-4 | Trabajo | Torre de papeles y un portátil |
| OB-5 | Actuación | Foco y máscaras de teatro |
| OB-6 | Falta de apoyo a la EP | Muro de gran altura |

#### 3.1.3 Cielo y felicitación

| ID | Requisito | Prioridad | Origen | Verif. |
|---|---|---|---|---|
| RF-12 | Al superar OB-6, Pichu debe salir volando y el paisaje pixelado debe transformarse en el cielo en un máximo de 4 segundos. | Obligatorio | D | D |
| RF-13 | El cielo debe representar las estrellas visibles desde Parla el 1 de enero de 2027 a las 00:00, hora peninsular (31 de diciembre de 2026, 23:00 UTC). | Obligatorio | P | A, P |
| RF-14 | El cielo debe incluir las estrellas de magnitud 4,5 o más brillantes situadas dentro del encuadre. | Obligatorio | D | P |
| RF-15 | El encuadre debe mirar al sur y contener la constelación de Orión completa. | Obligatorio | D | A, D |
| RF-16 | Un grupo de estrellas animadas debe formar el número «2027», con independencia de cuántas haya recogido el jugador. | Obligatorio | P | D |
| RF-17 | El sistema debe mostrar exactamente este texto: «Feliz año nuevo 2027. Por mantener todo en pie.» | Obligatorio | P | P |
| RF-18 | El mensaje final debe ir acompañado de fuegos artificiales que no impidan leerlo. | Obligatorio | D | D |
| RF-19 | La pantalla final debe ofrecer un control para volver a jugar. | Deseable | D | D |

#### 3.1.4 Vista previa y generación

| ID | Requisito | Prioridad | Origen | Verif. |
|---|---|---|---|---|
| RF-20 | La página debe incluir título, descripción e imagen de 1200 × 630 píxeles en etiquetas Open Graph. | Obligatorio | D | P |
| RF-21 | Un único comando de Python debe generar todos los archivos de la página. | Obligatorio | D | P |
| RF-22 | El promotor debe poder cambiar los textos, los obstáculos, el lugar y la fecha en un solo archivo de configuración. | Obligatorio | D | P |
| RF-23 | Si la configuración no es válida, el generador debe detenerse e indicar qué campo hay que corregir. | Obligatorio | D | P |

#### 3.1.5 Sonido

| ID | Requisito | Prioridad | Origen | Verif. |
|---|---|---|---|---|
| RF-24 | La página debe tener una música de fondo suave, que empiece cuando el destinatario pulse un botón y nunca al abrir el enlace. | Obligatorio | P | P, D |
| RF-25 | El salto, el choque y la recogida de una estrella deben tener cada uno su efecto de sonido. | Obligatorio | P | P, D |
| RF-26 | El destinatario debe poder silenciar y reactivar el sonido durante el juego y en la pantalla final. | Obligatorio | D | P, D |

### 3.2 Requisitos de rendimiento

| ID | Requisito | Prioridad | Origen | Verif. |
|---|---|---|---|---|
| RR-01 | Los archivos necesarios para jugar no deben superar 1 MB en total, sin contar la imagen de vista previa. | Obligatorio | D | P |
| RR-02 | La pantalla de inicio debe poder usarse en un máximo de 3 segundos con una conexión de 10 Mbit/s. | Obligatorio | D | P |
| RR-03 | Una partida sin choques debe durar entre 30 y 40 segundos. | Obligatorio | D | P |
| RR-04 | La animación debe mantener al menos 30 imágenes por segundo en el móvil de pruebas. | Obligatorio | D | P |

### 3.3 Requisitos de usabilidad y accesibilidad

| ID | Requisito | Prioridad | Origen | Verif. |
|---|---|---|---|---|
| RU-01 | La interfaz debe estar en español. | Obligatorio | D | I |
| RU-02 | La página debe usarse en vertical desde 360 píxeles de ancho, sin desplazamiento horizontal. | Obligatorio | D | P |
| RU-03 | Los textos informativos deben tener un contraste mínimo de 4,5:1. | Obligatorio | D | A |
| RU-04 | Ningún efecto debe producir más de tres destellos por segundo. | Obligatorio | D | A |
| RU-05 | Si el dispositivo pide reducir el movimiento, la página debe suavizar la transición y los fuegos artificiales. | Deseable | D | D |
| RU-06 | El mensaje final debe estar disponible para lectores de pantalla. | Obligatorio | D | I |

### 3.4 Requisitos de interfaz

| ID | Requisito | Prioridad | Origen | Verif. |
|---|---|---|---|---|
| RI-01 | La página debe funcionar en las dos últimas versiones principales de Chrome para Android y Safari para iOS. | Obligatorio | D | D |
| RI-02 | La página debe servirse mediante HTTPS. | Obligatorio | D | I |

### 3.5 Requisitos de datos

| ID | Requisito | Prioridad | Origen | Verif. |
|---|---|---|---|---|
| RD-01 | Cada estrella debe conservar, como mínimo, su posición en el cielo y su magnitud. | Obligatorio | D | P |
| RD-02 | El repositorio debe indicar la procedencia y la licencia del catálogo de estrellas. | Obligatorio | D | I |

### 3.6 Restricciones de diseño

| ID | Requisito | Prioridad | Origen | Verif. |
|---|---|---|---|---|
| RC-01 | El generador y los cálculos astronómicos deben estar escritos en Python. | Obligatorio | P | I |
| RC-02 | El código Python debe cumplir PEP 8, comprobado con una herramienta automática. | Obligatorio | P | P |
| RC-03 | La página publicada debe ser estática. | Obligatorio | D | I |
| RC-04 | El repositorio debe llamarse `FelicitacionNochevieja2027` y seguir GitFlow, con ramas `feature/*` integradas en `develop`. | Obligatorio | P | I |
| RC-05 | Ningún cambio debe integrarse en `master` sin autorización expresa del promotor. Se exceptúa el commit inicial que crea la rama. | Obligatorio | P | I |
| RC-06 | La entrega debe incluir este documento, un documento de arquitectura y un manual de usuario. | Obligatorio | P | I |

### 3.7 Atributos de calidad

| ID | Requisito | Prioridad | Origen | Verif. |
|---|---|---|---|---|
| RA-01 | La página no debe usar cookies ni herramientas de seguimiento, ni recoger datos de los destinatarios. | Obligatorio | D | I, P |
| RA-02 | La página no debe cargar recursos de dominios ajenos a su alojamiento. | Obligatorio | D | P |
| RA-03 | Los únicos datos personales del promotor en la página deben ser su nombre, su apodo, su ciudad y los rasgos de su personaje. | Obligatorio | D | I |
| RA-04 | Las pruebas automáticas deben cubrir al menos el 80 % de las líneas del generador. | Obligatorio | D | P |

## 4. Verificación

### 4.1 Criterios de aceptación

La versión 1.0.0 estará lista para solicitar la autorización de publicación
cuando se cumplan estas condiciones:

1. Todos los requisitos obligatorios tienen un resultado favorable, salvo RI-02 y
   la vista previa real en WhatsApp, que solo pueden comprobarse tras publicar.
2. Se ha completado el recorrido jugando, sin saltar ningún obstáculo y usando
   «Saltar juego».
3. José Luis ha probado la felicitación y ha dado su conformidad.

### 4.2 Comprobaciones específicas

| Requisito | Comprobación |
|---|---|
| RF-09 | Simular una partida sin ninguna acción del jugador y confirmar que llega al cielo |
| RF-13 | Comparar la altura y el acimut de al menos cinco estrellas con una fuente independiente; diferencia máxima de 0,5° |
| RF-17 | Comparar el texto generado con el del requisito, carácter por carácter |
| RF-20 | Revisar las etiquetas antes de publicar y enviar el enlace a un chat de prueba después |
| RA-02 | Registrar las peticiones de red durante un recorrido completo |

### 4.3 Trazabilidad con las tareas

| Tarea | Requisitos |
|---|---|
| T0. Repositorio | RC-04, RC-05 |
| T1, T2 y T8. Documentación | RC-06 |
| T3. Base Python | RF-21, RF-22, RF-23, RC-01, RC-02, RC-03, RA-04 |
| T4. Cielo | RF-13, RF-14, RF-15, RD-01, RD-02 |
| T5. Juego | RF-02 a RF-11, RR-03, RR-04, RU-01, RU-02 |
| T6. Final | RF-12, RF-16 a RF-19, RU-03 a RU-06 |
| T7. Vista previa | RF-20 |
| Sonido, durante la T9 | RF-24, RF-25, RF-26 |
| T9. Pruebas finales | RR-01, RR-02, RI-01, RA-01, RA-02, RA-03 y repaso de todos los anteriores |
| T10. Publicación | RF-01, RI-02 |

## 5. Aprobación

| Nombre | Función | Decisión | Fecha |
|---|---|---|---|
| José Luis | Promotor | Aprobado | 30/12/2026 |
