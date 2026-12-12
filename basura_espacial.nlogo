;; =====================================================================
;; BASURA ESPACIAL - SIS-216 - Simulacion basada en agentes
;; 36 capas de 50 km (200-2000 km) + 1 capa alta (>2000 km)
;; 1 tick = 1 anio ; 1 tortuga = "escala" objetos reales
;; Orden de cada tick: lanzar -> explosiones -> choques -> fin de vida
;;                     -> remocion activa -> caida atmosferica -> registrar
;; =====================================================================

extensions [ csv ]

globals [
  anio                 ;; anio simulado (el ultimo que se completo)
  anio-final           ;; 2026 si validacion? esta prendido, si no anio-fin
  choques-anio         ;; choques catastroficos de este anio
  choques-acum         ;; choques catastroficos acumulados
  tabla-lanzamientos   ;; lista de [anio satelites cohetes]   (altas_y_reingresos_por_anio.csv)
  tabla-eventos        ;; lista de [anio capa fragmentos origen] (eventos_fragmentacion.csv)
  tabla-real           ;; lista de [anio satelites cohetes fragmentos total] (objetos_en_orbita_por_anio.csv)
  reparto-sat-antiguo  ;; probabilidad por capa de un satelite lanzado antes de 2019
  reparto-sat-nuevo    ;; probabilidad por capa de un satelite lanzado desde 2019
  reparto-cohete       ;; probabilidad por capa de un cohete lanzado
  reparto-bajo         ;; reparto uniforme en 200-350 km (capas 0, 1, 2)
  filas                ;; lista de 37 patchsets: la fila de patches de cada capa
  total-real           ;; total del catalogo real en este anio (-1 si no hay dato)
  error-pct            ;; error porcentual del total simulado contra el real
  velocidad            ;; velocidad relativa de choque (km/s)
  seg-por-anio         ;; segundos en un anio
  frac-baja-sat        ;; fraccion de satelites que va a 200-350 km antes de 2019 (calibrado)
  frac-baja-cohete     ;; fraccion de cohetes que va a 200-350 km (calibrado)
]

breed [ satelites satelite ]
breed [ cohetes cohete ]
breed [ fragmentos fragmento ]

turtles-own [ capa ]                                       ;; 0..36
satelites-own [ activo? edad cumple? anios-muerto plazo-caida ]
cohetes-own [ edad ]
fragmentos-own [ origen ]                                  ;; "explosion", "choque", "asat"

patches-own [
  num-capa             ;; 0..36 (= pycor)
  altitud-km           ;; punto medio de la capa
  volumen              ;; km3 de la cascara esferica de 50 km
  vida-orbital         ;; anios que tarda en caer un objeto muerto (tau)
  prob-caida           ;; 1 - e^(-1/tau)
  prob-caida-frag      ;; 1 - e^(-1/(frag-factor * tau))
]

;; =====================================================================
;; SETUP
;; =====================================================================

to setup
  clear-all
  set seg-por-anio 31557600
  set velocidad 10
  set frac-baja-sat 0.43
  set frac-baja-cohete 0.62
  aplicar-escenario
  set anio-final ifelse-value validacion? [ 2026 ] [ anio-fin ]
  configurar-capas
  cargar-datos
  set anio 1956
  set total-real -1
  set error-pct 0
  reset-ticks
end

;; El chooser mueve los sliders de politica de una vez.
;; "Personalizado" deja los sliders como estan (para BehaviorSpace).
to aplicar-escenario
  let esc substring escenario 0 2
  if esc = "E0" [ set cumplimiento 0   set plazo 25 set remocion 0 set lanz-sat-futuro 4000  set lanz-cohete-futuro 130 ]
  if esc = "E1" [ set cumplimiento 0.9 set plazo 25 set remocion 0 set lanz-sat-futuro 4000  set lanz-cohete-futuro 130 ]
  if esc = "E2" [ set cumplimiento 0.9 set plazo 5  set remocion 0 set lanz-sat-futuro 4000  set lanz-cohete-futuro 130 ]
  if esc = "E3" [ set cumplimiento 0.9 set plazo 5  set remocion 5 set lanz-sat-futuro 4000  set lanz-cohete-futuro 130 ]
  if esc = "E4" [ set cumplimiento 0.9 set plazo 5  set remocion 0 set lanz-sat-futuro 10000 set lanz-cohete-futuro 130 ]
end

to configurar-capas
  ask patches [
    set num-capa pycor
    ifelse pycor < 36 [
      set altitud-km 225 + 50 * pycor
      set vida-orbital tau400 * exp ((altitud-km - 400) / hs)
      set pcolor 100 + 3 * pycor / 36
    ] [
      ;; capa alta (> 2000 km, incluye GEO): no hay roce atmosferico
      set altitud-km 20000
      set vida-orbital 1e9
      set pcolor 121
    ]
    set volumen 4 * pi * ((6371 + altitud-km) ^ 2) * 50
    set prob-caida 1 - exp (-1 / vida-orbital)
    set prob-caida-frag 1 - exp (-1 / (frag-factor * vida-orbital))
  ]
  ;; resaltar la banda mas peligrosa 750-900 km (capas 11, 12, 13)
  ask patches with [ pycor >= 11 and pycor <= 13 ] [ set pcolor 112 ]
  ;; etiquetas de altitud
  ask patches with [ pxcor = 4 and pycor < 36 and pycor mod 4 = 0 ] [
    set plabel (word (200 + 50 * pycor) " km")
    set plabel-color gray
  ]
  ask patch 5 36 [ set plabel ">2000 km" set plabel-color gray ]
  set filas map [ c -> patches with [ pycor = c ] ] range 37
end

;; =====================================================================
;; CARGA DE DATOS (extension csv)
;; =====================================================================

to cargar-datos
  ;; --- Lanzamientos por anio (entrada) ---
  ;; columnas: anio, altas_carga_util, altas_cuerpos_cohete, ...
  set tabla-lanzamientos map [ r -> (list item 0 r item 1 r item 2 r) ]
    but-first csv:from-file "DATOS CSV/altas_y_reingresos_por_anio.csv"

  ;; --- Curva real (solo validacion, nunca entra al modelo) ---
  ;; columnas: anio, fecha_corte, satelites_carga_util, cuerpos_cohete, fragmentos, desconocidos, total
  set tabla-real map [ r -> (list item 0 r item 2 r item 3 r item 4 r item 6 r) ]
    but-first csv:from-file "DATOS CSV/objetos_en_orbita_por_anio.csv"

  ;; --- Eventos de fragmentacion (entrada) ---
  ;; Los choques (Iridium-Cosmos 2009) NO se inyectan: los genera el modelo.
  set tabla-eventos []
  foreach but-first csv:from-file "DATOS CSV/eventos_fragmentacion.csv" [ r ->
    let causa item 4 r
    if not member? "hoque" causa [
      let rango (word item 3 r)
      let guion position "-" rango
      let h-media ((read-from-string (substring rango 0 guion)) + (read-from-string (substring rango (guion + 1) (length rango)))) / 2
      let c capa-de-altitud h-media
      let tipo ifelse-value (member? "ASAT" causa) [ "asat" ] [ "explosion" ]
      set tabla-eventos lput (list item 0 r c item 5 r tipo) tabla-eventos
    ]
  ]

  ;; --- Reparto por altitud (parametro) ---
  ;; columnas: rango, desde_km, hasta_km, satelites_activos, satelites_inactivos, cuerpos_cohete, ...
  let filas-dist but-first csv:from-file "DATOS CSV/distribucion_altitud_actual.csv"
  let activos-capa   n-values 37 [ 0 ]
  let inactivos-capa n-values 37 [ 0 ]
  let cohetes-capa   n-values 37 [ 0 ]
  foreach filas-dist [ r ->
    let desde item 1 r
    let c 36
    if is-number? desde [ set c capa-de-altitud (desde + 25) ]
    set activos-capa   replace-item c activos-capa   ((item c activos-capa)   + (item 3 r))
    set inactivos-capa replace-item c inactivos-capa ((item c inactivos-capa) + (item 4 r))
    set cohetes-capa   replace-item c cohetes-capa   ((item c cohetes-capa)   + (item 5 r))
  ]
  set reparto-bajo n-values 37 [ c -> ifelse-value (c <= 2) [ 1 / 3 ] [ 0 ] ]
  set reparto-sat-nuevo   normalizar activos-capa
  set reparto-sat-antiguo mezclar frac-baja-sat reparto-bajo (normalizar inactivos-capa)
  set reparto-cohete      mezclar frac-baja-cohete reparto-bajo (normalizar cohetes-capa)
end

to-report capa-de-altitud [ h ]
  if h < 200 [ report 0 ]
  if h >= 2000 [ report 36 ]
  report floor ((h - 200) / 50)
end

to-report normalizar [ lista ]
  let s sum lista
  report map [ x -> x / s ] lista
end

to-report mezclar [ f lista-a lista-b ]
  report (map [ [ a b ] -> f * a + (1 - f) * b ] lista-a lista-b)
end

;; =====================================================================
;; GO
;; =====================================================================

to go
  if anio >= anio-final [ stop ]
  set anio anio + 1
  lanzar
  explosiones
  choques
  fin-de-vida
  remocion-activa
  caida-atmosferica
  mover
  registrar
  tick
end

;; ---------------------------------------------------------------------
;; 1. Lanzar
;; ---------------------------------------------------------------------
to lanzar
  let n-sat 0
  let n-coh 0
  ifelse anio <= 2026 [
    let fila filter [ r -> first r = anio ] tabla-lanzamientos
    if not empty? fila [
      set n-sat item 1 first fila
      set n-coh item 2 first fila
    ]
  ] [
    set n-sat lanz-sat-futuro
    set n-coh lanz-cohete-futuro
  ]
  let reparto-s ifelse-value (anio >= 2019) [ reparto-sat-nuevo ] [ reparto-sat-antiguo ]
  create-satelites redondeo-azar (n-sat / escala) [
    ubicar sortear-capa reparto-s
    set activo? true
    set cumple? false
    set edad 0
    set shape "satelite"
    set size 0.9
    set color green
  ]
  create-cohetes redondeo-azar (n-coh / escala) [
    ubicar sortear-capa reparto-cohete
    set edad 0
    set shape "cohete"
    set size 0.9
    set color orange
  ]
end

;; ---------------------------------------------------------------------
;; 2. Explosiones de cohetes viejos + eventos conocidos del CSV
;; ---------------------------------------------------------------------
to explosiones
  ;; cada cohete real genera en promedio frag-expl fragmentos por anio,
  ;; asi que cada tortuga-cohete genera frag-expl tortugas-fragmento
  let tasa frag-expl * (ifelse-value (anio >= 1995) [ pasivacion ] [ 1 ])
  ask cohetes [
    let k random-poisson tasa
    if k > 0 [
      hatch-fragmentos k [ preparar-fragmento capa "explosion" ]
    ]
  ]
  ;; eventos del CSV (pruebas ASAT y explosiones grandes)
  foreach filter [ ev -> first ev = anio ] tabla-eventos [ ev ->
    crear-fragmentos (item 1 ev) (redondeo-azar ((item 2 ev) / escala)) (item 3 ev)
  ]
end

;; ---------------------------------------------------------------------
;; 3. Choques (probabilidad por capa, teoria cinetica / metodo CUBE)
;;    lambda = (1/2 I^2 + f-letal I F) * sigma * v / V   [por segundo]
;; ---------------------------------------------------------------------
to choques
  set choques-anio 0
  foreach range 36 [ c ->
    let fila item c filas
    let act (satelites-on fila) with [ activo? ]
    let muertos (turtle-set ((satelites-on fila) with [ not activo? ]) (cohetes-on fila))
    let n-act count act
    let n-muertos count muertos
    let peso-grandes n-muertos + (1 - evasion) * n-act     ;; los activos esquivan
    let grandes peso-grandes * escala                      ;; I en objetos reales
    let frags (count fragmentos-on fila) * escala          ;; F en objetos reales
    let lam (0.5 * grandes ^ 2 + f-letal * grandes * frags) * sigma * velocidad / ([ volumen ] of patch 0 c) * seg-por-anio
    if lam > 0 [
      repeat random-poisson lam [
        ;; se destruye un objeto grande de la capa (los activos pesan 1 %)
        ifelse random-float peso-grandes < n-muertos [
          if any? muertos [ ask one-of muertos [ die ] ]
        ] [
          if any? act [ ask one-of act [ die ] ]
        ]
        crear-fragmentos c redondeo-azar (n-col / escala) "choque"
        set choques-anio choques-anio + 1
      ]
    ]
  ]
  set choques-acum choques-acum + choques-anio
end

;; ---------------------------------------------------------------------
;; 4. Fin de vida y regla de desorbitar
;; ---------------------------------------------------------------------
to fin-de-vida
  ;; hasta 2026 rige el cumplimiento historico; desde 2027 la politica
  let cu ifelse-value (anio <= 2026) [ cumplimiento-historico ] [ cumplimiento ]
  let pl ifelse-value (anio <= 2026) [ 25 ] [ plazo ]
  ask satelites with [ activo? ] [
    set edad edad + 1
    if random-float 1 < (1 / vida-util) [
      set activo? false
      set color gray
      set anios-muerto 0
      if random-float 1 < cu [
        set cumple? true
        set plazo-caida 1 + random pl       ;; cae dentro del plazo como maximo
        set color gray + 2
      ]
    ]
  ]
end

;; ---------------------------------------------------------------------
;; 5. Remocion activa: se retiran objetos grandes muertos de las capas mas llenas
;; ---------------------------------------------------------------------
to remocion-activa
  if anio <= 2026 [ stop ]
  repeat redondeo-azar (remocion / escala) [
    let candidatos (turtle-set (satelites with [ not activo? and capa < 36 ]) (cohetes with [ capa < 36 ]))
    let en-banda candidatos with [ capa >= 11 and capa <= 15 ]      ;; 750-1000 km
    ifelse objetivo-remocion = "750-1000 km" and any? en-banda [
      ;; como recomienda la ESA: donde los objetos duran mas de 100 anios
      ask one-of en-banda [ die ]
    ] [
      ;; capas mas llenas
      if any? candidatos [
        let capas-con remove-duplicates [ capa ] of candidatos
        let c first sort-by [ [ a b ] -> (count turtles-on (item a filas)) > (count turtles-on (item b filas)) ] capas-con
        ask one-of candidatos with [ capa = c ] [ die ]
      ]
    ]
  ]
end

;; ---------------------------------------------------------------------
;; 6. Caida atmosferica: p = 1 - e^(-1/tau). Los activos no caen.
;; ---------------------------------------------------------------------
to caida-atmosferica
  ask satelites with [ not activo? ] [
    if random-float 1 < prob-caida [ die ]
    if cumple? [
      set anios-muerto anios-muerto + 1
      if anios-muerto >= plazo-caida [ die ]
    ]
  ]
  ask cohetes [
    set edad edad + 1
    if random-float 1 < prob-caida [ die ]
  ]
  ask fragmentos [
    if random-float 1 < prob-caida-frag [ die ]
  ]
end

;; ---------------------------------------------------------------------
;; Movimiento (solo visual): las capas bajas avanzan mas rapido
;; ---------------------------------------------------------------------
to mover
  ask turtles [ fd (0.2 + 0.04 * (36 - capa)) ]
end

;; ---------------------------------------------------------------------
;; 7. Registrar
;; ---------------------------------------------------------------------
to registrar
  let fila filter [ r -> first r = anio ] tabla-real
  ifelse empty? fila [
    set total-real -1
    set error-pct 0
  ] [
    set total-real item 4 first fila
    set error-pct 100 * (total - total-real) / total-real
  ]
end

;; =====================================================================
;; AUXILIARES
;; =====================================================================

;; tortuga: se coloca en la fila de su capa, en una x al azar
to ubicar [ c ]
  set capa c
  set heading 90
  setxy random-xcor (c - 0.4 + random-float 0.8)
end

to preparar-fragmento [ c tipo ]
  set capa c
  set heading 90
  setxy (xcor + random-normal 0 1.5) (c - 0.4 + random-float 0.8)
  set origen tipo
  set shape "dot"
  set size 0.6
  set color ifelse-value (tipo = "choque") [ red + 2 ] [ ifelse-value (tipo = "asat") [ red - 2 ] [ red ] ]
end

to crear-fragmentos [ c n tipo ]
  create-fragmentos n [
    setxy random-xcor c
    preparar-fragmento c tipo
  ]
end

;; sortea una capa segun una lista de 37 probabilidades
to-report sortear-capa [ reparto ]
  let r random-float 1
  let i 0
  let acum item 0 reparto
  while [ r > acum and i < 36 ] [
    set i i + 1
    set acum acum + item i reparto
  ]
  report i
end

;; redondeo estocastico: 2.3 -> 2 con prob 0.7, 3 con prob 0.3
to-report redondeo-azar [ x ]
  let base floor x
  report base + (ifelse-value (random-float 1 < x - base) [ 1 ] [ 0 ])
end

;; =====================================================================
;; REPORTEROS (en objetos reales = tortugas x escala) - para BehaviorSpace
;; =====================================================================

to-report total        report (count turtles) * escala end
to-report activos      report (count satelites with [ activo? ]) * escala end
to-report sat-muertos  report (count satelites with [ not activo? ]) * escala end
to-report n-satelites  report (count satelites) * escala end
to-report n-cohetes    report (count cohetes) * escala end
to-report n-fragmentos report (count fragmentos) * escala end
to-report frag-750-900 report (count fragmentos with [ capa >= 11 and capa <= 13 ]) * escala end
to-report objetos-capa [ c ] report (count turtles-on (item c filas)) * escala end
to-report fin?         report anio >= anio-final end

to-report error-texto
  ifelse total-real > 0 [ report precision error-pct 1 ] [ report "n/d" ]
end
@#$#@#$#@
GRAPHICS-WINDOW
210
10
818
463
-1
-1
12.0
1
9
1
1
1
0
1
0
1
0
49
0
36
1
1
1
años
30.0

BUTTON
5
10
95
45
NIL
setup
NIL
1
T
OBSERVER
NIL
S
NIL
NIL
1

BUTTON
105
10
200
45
NIL
go
T
1
T
OBSERVER
NIL
G
NIL
NIL
0

BUTTON
5
50
95
85
un año
go
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
0

SWITCH
105
50
200
83
validacion?
validacion?
0
1
-1000

CHOOSER
5
90
200
135
escenario
escenario
"E0 nadie desorbita" "E1 regla 25 años 90%" "E2 regla 5 años 90%" "E3 regla 5 años + remocion" "E4 10000 sat/año + regla 5" "Personalizado"
1

TEXTBOX
8
140
200
158
Política (desde 2027)
12
0.0
1

SLIDER
5
158
200
191
cumplimiento
cumplimiento
0
1
0.9
0.05
1
NIL
HORIZONTAL

SLIDER
5
193
200
226
plazo
plazo
1
50
25.0
1
1
años
HORIZONTAL

SLIDER
5
228
200
261
remocion
remocion
0
200
0.0
5
1
obj/año
HORIZONTAL

SLIDER
5
263
200
296
lanz-sat-futuro
lanz-sat-futuro
0
15000
4000.0
500
1
NIL
HORIZONTAL

SLIDER
5
298
200
331
lanz-cohete-futuro
lanz-cohete-futuro
0
500
130.0
10
1
NIL
HORIZONTAL

SLIDER
5
333
200
366
anio-fin
anio-fin
2027
2150
2100.0
1
1
NIL
HORIZONTAL

TEXTBOX
8
372
200
390
Modelo
12
0.0
1

SLIDER
5
390
200
423
escala
escala
1
50
10.0
1
1
obj/tortuga
HORIZONTAL

SLIDER
5
425
200
458
vida-util
vida-util
1
20
7.0
1
1
años
HORIZONTAL

SLIDER
5
460
200
493
cumplimiento-historico
cumplimiento-historico
0
1
0.0
0.05
1
NIL
HORIZONTAL

CHOOSER
5
495
200
540
objetivo-remocion
objetivo-remocion
"750-1000 km" "capas mas llenas"
0

MONITOR
210
470
280
515
Año
anio
0
1
11

MONITOR
283
470
368
515
Total
total
0
1
11

MONITOR
371
470
456
515
Total real
total-real
0
1
11

MONITOR
459
470
529
515
Error %
error-texto
1
1
11

MONITOR
532
470
607
515
Activos
activos
0
1
11

MONITOR
610
470
690
515
Fragmentos
n-fragmentos
0
1
11

MONITOR
693
470
763
515
Choques
choques-acum
0
1
11

MONITOR
766
470
846
515
Frag 750-900
frag-750-900
0
1
11

TEXTBOX
212
522
600
540
Parámetros físicos (literatura y calibrados del prototipo)
12
0.0
1

SLIDER
210
540
405
573
sigma
sigma
0.000001
0.00005
1.0E-5
0.000001
1
km2
HORIZONTAL

SLIDER
410
540
605
573
f-letal
f-letal
0
1
0.1
0.01
1
NIL
HORIZONTAL

SLIDER
610
540
805
573
evasion
evasion
0
1
0.99
0.01
1
NIL
HORIZONTAL

SLIDER
210
575
405
608
n-col
n-col
0
3000
1000.0
50
1
frag
HORIZONTAL

SLIDER
410
575
605
608
frag-expl
frag-expl
0
1
0.2
0.01
1
NIL
HORIZONTAL

SLIDER
610
575
805
608
pasivacion
pasivacion
0
1
0.44
0.01
1
NIL
HORIZONTAL

SLIDER
210
610
405
643
frag-factor
frag-factor
0.1
2
0.77
0.01
1
NIL
HORIZONTAL

SLIDER
410
610
605
643
tau400
tau400
0.1
5
1.5
0.1
1
años
HORIZONTAL

SLIDER
610
610
805
643
hs
hs
40
150
87.0
1
1
km
HORIZONTAL

PLOT
855
10
1255
210
Total en órbita: real vs simulado
año
objetos
1957.0
2026.0
0.0
1000.0
true
true
"set-plot-x-range 1957 anio-final" ""
PENS
"simulado" 1.0 0 -955883 true "" "if anio >= 1957 [ plotxy anio total ]"
"real" 1.0 0 -13345367 true "" "if total-real > 0 [ plotxy anio total-real ]"

PLOT
855
215
1255
415
Objetos por tipo
año
objetos
1957.0
2026.0
0.0
1000.0
true
true
"set-plot-x-range 1957 anio-final" ""
PENS
"activos" 1.0 0 -10899396 true "" "if anio >= 1957 [ plotxy anio activos ]"
"sat. muertos" 1.0 0 -7500403 true "" "if anio >= 1957 [ plotxy anio sat-muertos ]"
"cohetes" 1.0 0 -955883 true "" "if anio >= 1957 [ plotxy anio n-cohetes ]"
"fragmentos" 1.0 0 -2674135 true "" "if anio >= 1957 [ plotxy anio n-fragmentos ]"

PLOT
855
420
1255
580
Choques catastróficos acumulados
año
choques
1957.0
2026.0
0.0
5.0
true
false
"set-plot-x-range 1957 anio-final" ""
PENS
"choques" 1.0 0 -5825686 true "" "if anio >= 1957 [ plotxy anio choques-acum ]"

PLOT
855
585
1255
760
Objetos por capa (0 = 200 km ... 35 = 1950 km, 36 = >2000)
capa
objetos
0.0
37.0
0.0
1000.0
true
false
"" ""
PENS
"objetos" 1.0 1 -13791810 true "" "plot-pen-reset\nforeach range 37 [ c -> plotxy c objetos-capa c ]"
@#$#@#$#@
## ¿QUÉ ES?

Modelo de agentes de la **basura espacial en órbita baja** (SIS-216). Pregunta: ¿qué regla (plazo de desorbitado, cumplimiento, remoción activa) evita que la basura crezca sin control hasta 2100?

La órbita se divide en **36 capas de 50 km** (200–2000 km) más **una capa alta** (>2000 km, incluye GEO). Cada fila de patches es una capa: fila 0 = 200–250 km … fila 35 = 1950–2000 km, fila 36 = más de 2000 km. El eje X es solo la posición a lo largo de la órbita (visual). 1 tick = 1 año; 1 tortuga = `escala` objetos reales.

## AGENTES

* **satelites**: verde = activo, gris = muerto (gris claro = cumple la regla y caerá dentro del plazo).
* **cohetes** (naranja): cuerpos de cohete; pueden explotar y caen por roce.
* **fragmentos** (rojo; rojo claro = de choque, rojo oscuro = ASAT).

## CÓMO FUNCIONA (orden de cada tick)

1. **Lanzar**: satélites y cohetes del año (CSV hasta 2026, sliders después). La capa se sortea con `distribucion_altitud_actual.csv` (antes de 2019: 43 % de satélites y 62 % de cohetes a 200–350 km).
2. **Explosiones**: cada cohete genera `frag-expl` fragmentos/año (× `pasivacion` desde 1995). Se inyectan los eventos de `eventos_fragmentacion.csv` (ASAT y explosiones; los choques no, porque los genera el modelo).
3. **Choques**: por capa, λ = (½ I² + f-letal · I · F) · σ · v / V (activos cuentan 1 %), número de choques = `random-poisson λ`. Cada choque elimina un objeto grande y crea `n-col` fragmentos.
4. **Fin de vida**: los activos mueren con prob. 1/`vida-util`; con prob. `cumplimiento` caen dentro de `plazo` años.
5. **Remoción activa** (desde 2027): se retiran `remocion` objetos grandes muertos de las capas más llenas.
6. **Caída atmosférica**: p = 1 − e^(−1/τ), τ(h) = `tau400` · e^((h−400)/`hs`); fragmentos τ × `frag-factor`.
7. **Registrar** total y error contra `objetos_en_orbita_por_anio.csv`.

## CÓMO USARLO

* **validacion? = On**: corre 1957–2026 con datos reales y dibuja la curva real (azul). Punto de control: el total en 2026 debe dar cerca de 35 000.
* **validacion? = Off**: corre 1957–`anio-fin`; desde 2027 usa la política del `escenario` (E0…E4). Elegir **Personalizado** para mover los sliders a mano (y en BehaviorSpace).
* Los CSV se leen desde la carpeta `DATOS CSV/` junto al modelo.

## BEHAVIORSPACE

Ya vienen armados los experimentos de la guía (Tools → BehaviorSpace): validación, calibración cruzada, escenarios, remoción, sensibilidad de sigma y f-letal, y lanzamientos. Exportar como *Table output*; en pandas se lee con `pd.read_csv(archivo, skiprows=6)`.

## LIMITACIONES

Sin ciclo solar, sin inclinación de órbitas, sin objetos < 10 cm, GEO no se simula en detalle; `sigma` y `f-letal` no están calibrados (de ahí el análisis de sensibilidad). Con `escala` > 1, cada choque o remoción quita una tortuga entera (= `escala` objetos).
@#$#@#$#@
default
true
0
Polygon -7500403 true true 150 5 40 250 150 205 260 250

circle
false
0
Circle -7500403 true true 0 0 300

dot
false
0
Circle -7500403 true true 90 90 120

satelite
false
0
Rectangle -7500403 true true 120 105 180 195
Rectangle -7500403 true true 15 130 105 170
Rectangle -7500403 true true 195 130 285 170
Line -7500403 true 105 150 120 150
Line -7500403 true 180 150 195 150

cohete
false
0
Polygon -7500403 true true 150 15 180 75 180 240 120 240 120 75
Polygon -7500403 true true 120 195 75 270 120 240
Polygon -7500403 true true 180 195 225 270 180 240
@#$#@#$#@
NetLogo 6.4.0
@#$#@#$#@
setup
repeat 70 [ go ]
@#$#@#$#@
@#$#@#$#@
<experiments>
  <experiment name="1-validacion" repetitions="20" runMetricsEveryStep="true">
    <setup>setup</setup>
    <go>go</go>
    <metric>anio</metric>
    <metric>total</metric>
    <metric>total-real</metric>
    <metric>activos</metric>
    <metric>sat-muertos</metric>
    <metric>n-satelites</metric>
    <metric>n-cohetes</metric>
    <metric>n-fragmentos</metric>
    <metric>choques-anio</metric>
    <metric>choques-acum</metric>
    <metric>frag-750-900</metric>
    <enumeratedValueSet variable="validacion?">
      <value value="true"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="escala">
      <value value="10"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="2-calibracion-cruzada" repetitions="5" runMetricsEveryStep="true">
    <setup>setup</setup>
    <go>go</go>
    <metric>anio</metric>
    <metric>total</metric>
    <metric>total-real</metric>
    <metric>n-satelites</metric>
    <metric>n-cohetes</metric>
    <metric>n-fragmentos</metric>
    <enumeratedValueSet variable="validacion?">
      <value value="true"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="frag-expl">
      <value value="0.1"/>
      <value value="0.15"/>
      <value value="0.2"/>
      <value value="0.25"/>
      <value value="0.3"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="pasivacion">
      <value value="0.3"/>
      <value value="0.44"/>
      <value value="0.6"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="frag-factor">
      <value value="0.6"/>
      <value value="0.77"/>
      <value value="1"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="3-escenarios" repetitions="20" runMetricsEveryStep="true">
    <setup>setup</setup>
    <go>go</go>
    <metric>anio</metric>
    <metric>total</metric>
    <metric>activos</metric>
    <metric>sat-muertos</metric>
    <metric>n-cohetes</metric>
    <metric>n-fragmentos</metric>
    <metric>choques-anio</metric>
    <metric>choques-acum</metric>
    <metric>frag-750-900</metric>
    <enumeratedValueSet variable="validacion?">
      <value value="false"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="anio-fin">
      <value value="2100"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="escenario">
      <value value="&quot;E0 nadie desorbita&quot;"/>
      <value value="&quot;E1 regla 25 años 90%&quot;"/>
      <value value="&quot;E2 regla 5 años 90%&quot;"/>
      <value value="&quot;E3 regla 5 años + remocion&quot;"/>
      <value value="&quot;E4 10000 sat/año + regla 5&quot;"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="4-remocion" repetitions="20" runMetricsEveryStep="true">
    <setup>setup</setup>
    <go>go</go>
    <metric>anio</metric>
    <metric>total</metric>
    <metric>n-fragmentos</metric>
    <metric>choques-acum</metric>
    <metric>frag-750-900</metric>
    <enumeratedValueSet variable="validacion?">
      <value value="false"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="escenario">
      <value value="&quot;Personalizado&quot;"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="cumplimiento">
      <value value="0.9"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="plazo">
      <value value="5"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="lanz-sat-futuro">
      <value value="4000"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="lanz-cohete-futuro">
      <value value="130"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="objetivo-remocion">
      <value value="&quot;750-1000 km&quot;"/>
      <value value="&quot;capas mas llenas&quot;"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="remocion">
      <value value="0"/>
      <value value="20"/>
      <value value="50"/>
      <value value="100"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="5a-sensibilidad-sigma" repetitions="10" runMetricsEveryStep="false">
    <setup>setup</setup>
    <go>go</go>
    <metric>anio</metric>
    <metric>total</metric>
    <metric>n-fragmentos</metric>
    <metric>choques-acum</metric>
    <enumeratedValueSet variable="validacion?">
      <value value="false"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="escenario">
      <value value="&quot;E1 regla 25 años 90%&quot;"/>
      <value value="&quot;E2 regla 5 años 90%&quot;"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="f-letal">
      <value value="0.1"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="sigma">
      <value value="5.0E-6"/>
      <value value="2.0E-5"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="5b-sensibilidad-f-letal" repetitions="10" runMetricsEveryStep="false">
    <setup>setup</setup>
    <go>go</go>
    <metric>anio</metric>
    <metric>total</metric>
    <metric>n-fragmentos</metric>
    <metric>choques-acum</metric>
    <enumeratedValueSet variable="validacion?">
      <value value="false"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="escenario">
      <value value="&quot;E1 regla 25 años 90%&quot;"/>
      <value value="&quot;E2 regla 5 años 90%&quot;"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="sigma">
      <value value="1.0E-5"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="f-letal">
      <value value="0.05"/>
      <value value="0.2"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="6-lanzamientos" repetitions="10" runMetricsEveryStep="true">
    <setup>setup</setup>
    <go>go</go>
    <metric>anio</metric>
    <metric>total</metric>
    <metric>n-fragmentos</metric>
    <metric>choques-acum</metric>
    <enumeratedValueSet variable="validacion?">
      <value value="false"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="escenario">
      <value value="&quot;Personalizado&quot;"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="cumplimiento">
      <value value="0.9"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="plazo">
      <value value="5"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="remocion">
      <value value="0"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="lanz-cohete-futuro">
      <value value="130"/>
    </enumeratedValueSet>
    <steppedValueSet variable="lanz-sat-futuro" first="2000" step="2000" last="10000"/>
  </experiment>
</experiments>
@#$#@#$#@
@#$#@#$#@
default
0.0
-0.2 0 0.0 1.0
0.0 1 1.0 0.0
0.2 0 0.0 1.0
link direction
true
0
Line -7500403 true 150 150 90 180
Line -7500403 true 150 150 210 180
@#$#@#$#@
0
@#$#@#$#@
