# Graph Report - FelicitacionNochevieja2027  (2027-01-01)

## Corpus Check
- Corpus is ~19,958 words - fits in a single context window. You may not need a graph.

## Summary
- 549 nodes · 958 edges · 28 communities (20 shown, 8 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 76 edges (avg confidence: 0.9)
- Token cost: 205,943 input · 0 output

## Community Hubs (Navigation)
- Documentación y requisitos
- Generador y línea de órdenes
- Configuración y su validación
- Lógica de la partida
- Pruebas de cielo y configuración
- Escena y pantallas del juego
- Cálculo astronómico del cielo
- Vista previa para compartir
- Flujo de comprobaciones CI
- Pruebas de la vista previa
- Flujo de publicación en Pages
- Cielo estrellado en pantalla
- Pruebas en navegador
- Música y efectos de sonido
- Recorrido completo en navegador
- Pruebas de los dibujos
- Datos compartidos de pruebas
- Fuegos artificiales
- Preparación de navegadores
- Controles, destellos y encuadre
- Servidor local silencioso
- Pruebas de sonido
- Saltar y repetir el juego
- Prueba de pantalla inicial
- Prueba de la transición
- Prueba de contraste
- Paquete felicitacion

## God Nodes (most connected - your core abstractions)
1. `cargar()` - 25 edges
2. `validar()` - 22 edges
3. `Escena` - 19 edges
4. `ConfiguracionError` - 14 edges
5. `Sonido` - 14 edges
6. `generar()` - 14 edges
7. `crear_vista_previa()` - 14 edges
8. `_adelantar()` - 13 edges
9. `calcular_cielo()` - 12 edges
10. `Cielo` - 11 edges

## Surprising Connections (you probably didn't know these)
- `proyectar()` --implements--> `Proyección estereográfica`  [INFERRED]
  src/felicitacion/cielo.py → docs/02-arquitectura.md
- `calcular_cielo()` --conceptually_related_to--> `Cielo de Parla a las 00:00 del 01/01/2027`  [INFERRED]
  src/felicitacion/cielo.py → docs/imagenes/pantallas.png
- `Mensajes de error del generador` --conceptually_related_to--> `ConfiguracionError`  [INFERRED]
  docs/03-manual-usuario.md → src/felicitacion/configuracion.py
- `Obstáculo «Ensayo» y frase de tropiezo` --conceptually_related_to--> `Obstaculo`  [INFERRED]
  docs/imagenes/pantallas.png → src/felicitacion/configuracion.py
- `Numero` --implements--> `Número 2027 formado con estrellas`  [INFERRED]
  src/felicitacion/estaticos/cielo.js → docs/imagenes/pantallas.png

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Flujo de generación y publicación de la página** — docs_02_arquitectura_felicitacion_toml, src_felicitacion_datos_licencia_estrellas_estrellas_csv, docs_02_arquitectura_da_05, src_felicitacion_plantillas_index_html, src_felicitacion_generador, docs_02_arquitectura_github_pages [EXTRACTED 1.00]
- **Recorrido del juego a la felicitación** — docs_01_requisitos_rf_06, docs_01_requisitos_rf_12, docs_01_requisitos_rf_13, docs_01_requisitos_rf_16, docs_01_requisitos_rf_17, docs_01_requisitos_rf_18 [EXTRACTED 1.00]
- **Módulos de JavaScript de la página** — src_felicitacion_estaticos_principal, src_felicitacion_estaticos_partida, src_felicitacion_estaticos_dibujo, src_felicitacion_estaticos_cielo, src_felicitacion_estaticos_fuegos, src_felicitacion_estaticos_sonido [EXTRACTED 1.00]
- **Recorrido de la felicitación: inicio, juego y final** — docs_imagenes_pantallas_pantalla_de_inicio, docs_imagenes_pantallas_pantalla_de_juego, docs_imagenes_pantallas_pantalla_final [INFERRED 0.95]

## Communities (28 total, 8 thin omitted)

### Community 0 - "Documentación y requisitos"
Cohesion: 0.05
Nodes (50): Forma de trabajo, Ramas GitFlow, Especificación de requisitos de software (FN2027-SRS), ISO/IEC/IEEE 29148:2018, Pichu (personaje), Promotor (José Luis, «Pichu»), RA-01 a RA-03 Privacidad sin recursos externos, RC-02 Cumplimiento de PEP 8 (+42 more)

### Community 1 - "Generador y línea de órdenes"
Cohesion: 0.06
Nodes (14): RF-21 Un único comando genera la página, main(), cargar_catalogo(), _calcular_estrellas(), _comprobar_destino(), crear_html(), datos_pagina(), DestinoError (+6 more)

### Community 2 - "Configuración y su validación"
Cohesion: 0.08
Nodes (23): Mensaje de felicitación con «Volver a jugar», cargar(), Configuracion, _grados(), Lugar, _momento(), Obstaculo, _obstaculo() (+15 more)

### Community 3 - "Lógica de la partida"
Cohesion: 0.08
Nodes (42): RF-08 Tropiezo de máximo 1,5 segundos, RF-09 La partida llega siempre al final, RR-03 Partida de 30 a 40 segundos, Contador de estrellas (0 / 27), densidadPantalla(), avanzar(), colocarEstrellas(), comprobarObstaculos() (+34 more)

### Community 4 - "Pruebas de cielo y configuración"
Cohesion: 0.08
Nodes (15): ConfiguracionError, catalogo(), lugar_y_momento(), test_coincide_con_el_observatorio_naval(), test_el_catalogo_esta_completo(), test_orientacion_del_encuadre(), test_archivo_ilegible(), test_archivo_inexistente() (+7 more)

### Community 5 - "Escena y pantallas del juego"
Cohesion: 0.11
Nodes (17): RF-06 Seis obstáculos de 2026, Capturas de las tres pantallas de la felicitación, Botón de sonido, Botón «Saltar juego», Ciudad nocturna de fondo, Obstáculo «Ensayo» y frase de tropiezo, Pantalla de inicio, Pantalla de juego (+9 more)

### Community 6 - "Cálculo astronómico del cielo"
Cohesion: 0.10
Nodes (13): RF-15 Encuadre al sur con Orión, Cálculo del cielo, Proyección estereográfica, calcular_cielo(), Estrella, posicion_horizontal(), _precesion(), proyectar() (+5 more)

### Community 7 - "Vista previa para compartir"
Cohesion: 0.12
Nodes (15): Vista previa: Pichu salta bajo el 2027, Año 2027 en bloques dorados, Cielo nocturno estrellado, Ciudad nocturna con ventanas iluminadas, Máscaras de teatro (comedia y tragedia), Pichu saltando (personaje pixelado), Taza humeante con corazón, Punto (+7 more)

### Community 8 - "Flujo de comprobaciones CI"
Cohesion: 0.08
Nodes (27): concurrency, cancel-in-progress, group, name, runs-on, steps, timeout-minutes, jobs (+19 more)

### Community 9 - "Pruebas de la vista previa"
Cohesion: 0.09
Nodes (9): _etiquetas(), _Etiquetas, ruta_imagen(), test_el_anio_sobrevive_al_recorte(), test_etiquetas_completas(), test_la_imagen_es_reproducible(), test_la_imagen_es_valida(), test_las_etiquetas_escapan_los_textos() (+1 more)

### Community 10 - "Flujo de publicación en Pages"
Cohesion: 0.10
Nodes (21): name, url, jobs, publicar, permissions, contents, id-token, pages (+13 more)

### Community 11 - "Cielo estrellado en pantalla"
Cohesion: 0.15
Nodes (7): RF-12 Transición del juego al cielo, RF-16 Las estrellas forman «2027», Cielo de Parla a las 00:00 del 01/01/2027, Número 2027 formado con estrellas, Cielo, esApaisada(), Numero

### Community 12 - "Pruebas en navegador"
Cohesion: 0.14
Nodes (6): _simular(), test_el_cielo_dibuja_cada_estrella(), test_hay_margen_para_saltar(), test_los_controles_no_se_tapan(), test_partida_perfecta(), test_sin_tocar_nada_se_llega_al_final()

### Community 13 - "Música y efectos de sonido"
Cohesion: 0.18
Nodes (4): BAJO, frecuencia(), MELODIA, Sonido

### Community 14 - "Recorrido completo en navegador"
Cohesion: 0.15
Nodes (7): _adelantar(), test_al_chocar_aparece_la_frase(), test_movimiento_reducido(), test_no_guarda_datos(), test_recorrido_completo(), test_silenciar(), test_sin_sintetizador_tambien_se_juega()

### Community 15 - "Pruebas de los dibujos"
Cohesion: 0.18
Nodes (4): test_cifras_bien_formadas(), test_dibujo_bien_formado(), test_el_muro_es_el_ultimo_y_el_mayor(), test_existen_todos_los_dibujos()

### Community 18 - "Preparación de navegadores"
Cohesion: 0.22
Nodes (4): direccion(), navegador(), pagina(), pagina_sonora()

### Community 19 - "Controles, destellos y encuadre"
Cohesion: 0.22
Nodes (4): test_controles_para_saltar(), test_las_estrellas_forman_el_anio(), test_los_fuegos_no_deslumbran(), test_todo_cabe_en_la_pantalla()

### Community 21 - "Pruebas de sonido"
Cohesion: 0.40
Nodes (3): _contar(), test_efectos_de_sonido(), test_la_musica_empieza_al_pulsar_un_boton()

### Community 22 - "Saltar y repetir el juego"
Cohesion: 0.40
Nodes (3): _estado(), test_saltar_el_juego(), test_se_puede_repetir_todo()

## Knowledge Gaps
- **6 isolated node(s):** `felicitacion`, `ISO/IEC/IEEE 29148:2018`, `ISO/IEC/IEEE 42010:2022`, `Pichu saltando (personaje pixelado)`, `Taza humeante con corazón` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 200 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Documento de arquitectura de software (FN2027-DAS)` connect `Documentación y requisitos` to `Generador y línea de órdenes`?**
  _High betweenness centrality (0.115) - this node is a cross-community bridge._
- **What connects `felicitacion`, `ISO/IEC/IEEE 29148:2018`, `ISO/IEC/IEEE 42010:2022` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Documentación y requisitos` be split into smaller, more focused modules?**
  _Cohesion score 0.05141242937853107 - nodes in this community are weakly interconnected._
- **Why does `Forma de trabajo` connect `Documentación y requisitos` to `Generador y línea de órdenes`, `Flujo de comprobaciones CI`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._
- **Should `Generador y línea de órdenes` be split into smaller, more focused modules?**
  _Cohesion score 0.06471631205673758 - nodes in this community are weakly interconnected._
- **Why does `Especificación de requisitos de software (FN2027-SRS)` connect `Documentación y requisitos` to `Generador y línea de órdenes`, `Lógica de la partida`, `Escena y pantallas del juego`, `Cálculo astronómico del cielo`, `Cielo estrellado en pantalla`?**
  _High betweenness centrality (0.093) - this node is a cross-community bridge._
- **Should `Configuración y su validación` be split into smaller, more focused modules?**
  _Cohesion score 0.07890070921985816 - nodes in this community are weakly interconnected._