# Informe de pruebas

**Proyecto:** Felicitación de Nochevieja 2027

| Campo | Valor |
|---|---|
| Identificador | FN2027-IP |
| Versión del documento | 1.1, con las comprobaciones posteriores a la publicación |
| Versión probada | 1.0.0 |
| Fecha | 31 de diciembre de 2026 |
| Requisitos | [FN2027-SRS, versión 1.2](01-requisitos.md) |

## 1. Resultado

La versión 1.0.0 supera todas las comprobaciones realizadas. **No se ha probado
en un iPhone real.** José Luis lo sabe y ha autorizado la publicación el 31 de
diciembre de 2026 con esa prueba pendiente.

## 2. Medios utilizados

| Medio | Detalle |
|---|---|
| Pruebas automáticas | 158: 90 del generador y 68 en navegador |
| Navegadores simulados | Chromium y WebKit, los motores de Chrome y Safari |
| Móvil real | Un Android con Chrome 159, pantalla de 360 × 664 y densidad 3, por wifi |

## 3. Resultados en el Android

José Luis hizo dos recorridos: uno con «Saltar juego», antes de añadir el sonido,
y una partida completa con la versión que lo incluye.

| Pantalla | Imágenes por segundo |
|---|---|
| Inicio | 58,8 |
| Juego | 59,5 |
| Transición | 59,4 |
| Cielo | 59,3 |
| Final, con fuegos artificiales | 59,7 |

No hubo errores ni desbordamiento horizontal, y el mensaje final se mostró
completo. En toda la partida hubo una sola pausa visible, de 67 milisegundos.

## 4. Resultados por requisito

| Requisitos | Comprobación | Resultado |
|---|---|---|
| RF-02 a RF-11 | Pruebas en navegador; recorridos en el Android; inspección de Pichu | Correcto |
| RF-12, RF-16 a RF-19 | Pruebas en navegador; la transición dura 3,4 segundos | Correcto |
| RF-13 a RF-15 | 29 estrellas comparadas con el Observatorio Naval de EE. UU.: diferencia máxima de 0,06° | Correcto |
| RF-20 | Etiquetas e imagen de 1200 × 630 píxeles | Correcto; falta verla en WhatsApp |
| RF-21 a RF-23 | Pruebas del generador y manual seguido en una copia limpia | Correcto |
| RF-24 a RF-26 | Notas registradas con un sintetizador simulado; partida con sonido en el Android | Correcto |
| RR-01 | Peso sin la vista previa: menos de 100 KB, con un límite de 1 MB | Correcto |
| RR-02 | Con 10 Mbit/s simulados se puede jugar en 0,9 segundos | Correcto |
| RR-03 | La partida perfecta dura entre 30 y 40 segundos | Correcto |
| RR-04 | 58,8 imágenes por segundo como mínimo en el Android | Correcto |
| RU-01 a RU-03 | Inspección, tamaños desde 360 píxeles y contraste calculado sobre fondo blanco | Correcto |
| RU-04 a RU-06 | Dos estallidos por segundo como máximo; movimiento reducido; mensaje en texto HTML | Correcto |
| RD-01, RD-02 | Pruebas del catálogo y créditos | Correcto |
| RC-01 a RC-06 | Inspección, ruff y autorización expresa para `master` | Correcto |
| RA-01, RA-02 | Sin cookies, almacenamiento ni peticiones externas en un recorrido completo | Correcto |
| RA-03 | Inspección. La dirección pública contiene además el usuario de GitHub, `jltoledano` | Correcto, con esa salvedad |
| RA-04 | Cobertura del 98,67 % | Correcto |
| RI-01 | Android con Chrome 159: correcto. No se han probado la versión anterior de Chrome ni Safari en un iPhone | **Parcial** |
| RF-01, RI-02 | Partida completa en el enlace público con Chromium y WebKit; HTTPS obligatorio | Correcto |

## 5. Pendiente

1. Abrir el enlace público en un iPhone, con sonido, antes de enviarlo a los
   grupos.
2. Comprobar la vista previa en un chat propio de WhatsApp.

Si falla algo, se corrige en una rama `hotfix/*`.
