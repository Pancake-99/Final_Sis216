# Basura espacial en NetLogo: código, widgets y explicación

> **Atajo:** lo más fácil es abrir directamente `basura_espacial.nlogo` (File → Open), que ya trae todo: código, widgets, gráficos y experimentos de BehaviorSpace. Esta guía sirve si quieres armarlo a mano o entender cada parte.

## 0. Orden para armarlo a mano

1. Abre NetLogo 6.4 → File → New. **Guarda el modelo en la carpeta del repo** (la misma que tiene la carpeta `DATOS CSV`), porque el código lee los CSV con rutas relativas.
2. **Primero crea los widgets** (sección 2). Si pegas el código antes, NetLogo dirá "Nothing named ESCALA has been defined", porque las variables de los sliders todavía no existen.
3. Pega el código (sección 5, al final de esta guía) en la pestaña **Code** y presiona **Check**.
4. Arma los gráficos y monitores (también sección 2).
5. Pon `validacion?` en On → **setup** → **go**.

---

## 2. Widgets y su configuración

### 2.1 El mundo (botón **Settings…** arriba de la vista)

| Opción | Valor |
|---|---|
| Location of origin | Corner → **Bottom Left** |
| min-pxcor / max-pxcor | **0** / **49** |
| min-pycor / max-pycor | **0** / **36** (37 filas = 37 capas) |
| Patch size | **12** |
| Font size | 9 |
| World wraps horizontally | ✅ **sí** |
| World wraps vertically | ❌ **no** |
| View updates | **on ticks** |
| Tick counter label | `años` |

### 2.2 Botones

| Texto que se ve | Comando | Forever | Tecla |
|---|---|---|---|
| setup | `setup` | no | S |
| go | `go` | ✅ sí | G |
| un año | `go` | no | — |

En `go` y `un año` marca *"Disable until ticks start"*.

### 2.3 Switch y chooser

| Tipo | Variable | Configuración |
|---|---|---|
| Switch | `validacion?` | On por defecto |
| Chooser | `objetivo-remocion` | opciones `"750-1000 km"` y `"capas mas llenas"` (por defecto 750-1000 km) |
| Chooser | `escenario` | opciones (escríbelas exactamente así, con comillas, una por línea): |

```
"E0 nadie desorbita"
"E1 regla 25 años 90%"
"E2 regla 5 años 90%"
"E3 regla 5 años + remocion"
"E4 10000 sat/año + regla 5"
"Personalizado"
```

El código solo mira los dos primeros caracteres (`E0`, `E1`…), así que lo importante es que empiecen así.

### 2.4 Sliders

**Política (se aplica desde 2027):**

| Variable | Mín | Máx | Incremento | Valor | Unidades |
|---|---|---|---|---|---|
| `cumplimiento` | 0 | 1 | 0.05 | 0.9 | |
| `plazo` | 1 | 50 | 1 | 25 | años |
| `remocion` | 0 | 200 | 5 | 0 | obj/año |
| `lanz-sat-futuro` | 0 | 15000 | 500 | 4000 | |
| `lanz-cohete-futuro` | 0 | 500 | 10 | 130 | |
| `anio-fin` | 2027 | 2150 | 1 | 2100 | |

**Modelo:**

| Variable | Mín | Máx | Incremento | Valor | Unidades |
|---|---|---|---|---|---|
| `escala` | 1 | 50 | 1 | 10 | obj/tortuga |
| `vida-util` | 1 | 20 | 1 | 7 | años |
| `cumplimiento-historico` | 0 | 1 | 0.05 | 0 | |

**Parámetros físicos:**

| Variable | Mín | Máx | Incremento | Valor | Unidades | Origen |
|---|---|---|---|---|---|---|
| `sigma` | 0.000001 | 0.00005 | 0.000001 | 0.00001 | km2 | literatura |
| `f-letal` | 0 | 1 | 0.01 | 0.1 | | literatura |
| `evasion` | 0 | 1 | 0.01 | 0.99 | | literatura |
| `n-col` | 0 | 3000 | 50 | 1000 | frag | eventos reales |
| `frag-expl` | 0 | 1 | 0.01 | 0.2 | | calibrado |
| `pasivacion` | 0 | 1 | 0.01 | 0.44 | | calibrado |
| `frag-factor` | 0.1 | 2 | 0.01 | 0.77 | | calibrado |
| `tau400` | 0.1 | 5 | 0.1 | 1.5 | años | datos de reingreso |
| `hs` | 40 | 150 | 1 | 87 | km | datos de reingreso |

> Si un slider no te deja poner un valor, revisa que el valor quepa entre mín y máx y que sea múltiplo del incremento.

### 2.5 Monitores

| Título | Reporter | Decimales |
|---|---|---|
| Año | `anio` | 0 |
| Total | `total` | 0 |
| Total real | `total-real` | 0 |
| Error % | `error-texto` | 1 |
| Activos | `activos` | 0 |
| Fragmentos | `n-fragmentos` | 0 |
| Choques | `choques-acum` | 0 |
| Frag 750-900 | `frag-750-900` | 0 |

### 2.6 Gráficos

En los tres primeros: X mín 1957, X máx 2026, Y mín 0, Y máx 1000, **Auto scale** ✅. En *Plot setup commands* pon:

```
set-plot-x-range 1957 anio-final
```

**Gráfico 1 – "Total en órbita: real vs simulado"** (Show legend ✅)

| Pen | Color | Modo | Pen update commands |
|---|---|---|---|
| simulado | naranja | Line | `if anio >= 1957 [ plotxy anio total ]` |
| real | azul | Line | `if total-real > 0 [ plotxy anio total-real ]` |

**Gráfico 2 – "Objetos por tipo"** (Show legend ✅)

| Pen | Color | Pen update commands |
|---|---|---|
| activos | verde | `if anio >= 1957 [ plotxy anio activos ]` |
| sat. muertos | gris | `if anio >= 1957 [ plotxy anio sat-muertos ]` |
| cohetes | naranja | `if anio >= 1957 [ plotxy anio n-cohetes ]` |
| fragmentos | rojo | `if anio >= 1957 [ plotxy anio n-fragmentos ]` |

**Gráfico 3 – "Choques catastróficos acumulados"**: Y máx 5, un pen `choques` color magenta:

```
if anio >= 1957 [ plotxy anio choques-acum ]
```

**Gráfico 4 – "Objetos por capa"**: X 0 a 37, Y 0 a 1000, Auto scale ✅, **sin** plot setup. Un pen `objetos`, color azul, **Mode: Bar**, con este update:

```
plot-pen-reset
foreach range 37 [ c -> plotxy c objetos-capa c ]
```

### 2.7 Formas (Tools → Turtle Shapes Editor)

El código usa las formas `satelite`, `cohete` y `dot`. `dot` ya viene en NetLogo. Para las otras dos: Turtle Shapes Editor → **New**, dibújalas (un cuadrado con dos paneles para el satélite y un cohete) y desmarca *Rotatable*. Si no quieres dibujarlas, cambia en el código `set shape "satelite"` y `set shape "cohete"` por `set shape "circle"` y `set shape "triangle"`.

### 2.8 BehaviorSpace

Si abres el `.nlogo` ya vienen creados. A mano: Tools → BehaviorSpace → New, por ejemplo para la validación:

- **Vary variables:** `["validacion?" true]`
- **Repetitions:** 20
- **Measure runs using these reporters:** `anio`, `total`, `total-real`, `activos`, `sat-muertos`, `n-satelites`, `n-cohetes`, `n-fragmentos`, `choques-anio`, `choques-acum`, `frag-750-900`
- **Measure runs at every step:** ✅
- **Setup commands:** `setup` · **Go commands:** `go` (el `go` se detiene solo al llegar al año final)

Para los escenarios: `["validacion?" false]`, `["anio-fin" 2100]` y `["escenario" "E0 nadie desorbita" "E1 regla 25 años 90%" "E2 regla 5 años 90%" "E3 regla 5 años + remocion" "E4 10000 sat/año + regla 5"]`.

Para remoción: `["escenario" "Personalizado"]`, `["cumplimiento" 0.9]`, `["plazo" 5]`, `["remocion" 0 20 50 100]`.

---

## 3. Explicación del código, parte por parte

### 3.1 `extensions [ csv ]`
Activa la extensión que lee archivos CSV. `csv:from-file "archivo"` devuelve una **lista de filas**, y cada fila es una lista de valores. Los números ya vienen como números y los textos como texto.

### 3.2 `globals`
Variables que comparte todo el modelo:
- `anio`: el año que se acaba de simular. Empieza en 1956 y cada `go` le suma 1.
- `anio-final`: 2026 si `validacion?` está prendido; si no, el valor del slider `anio-fin`.
- `choques-anio` y `choques-acum`: choques catastróficos del año y acumulados.
- `tabla-lanzamientos`, `tabla-real` y `tabla-eventos`: los CSV ya convertidos en listas.
- `reparto-sat-antiguo`, `reparto-sat-nuevo`, `reparto-cohete` y `reparto-bajo`: listas de **37 probabilidades**, una por capa, que dicen en qué altura nace cada objeto lanzado.
- `filas`: lista de 37 *patchsets*. `item 5 filas` son todos los patches de la capa 5, y sirve para contar rápido las tortugas de una capa.
- `total-real` y `error-pct`: el dato real del año y el error del modelo contra él.
- `velocidad` (10 km/s), `seg-por-anio` (31 557 600 s), y `frac-baja-sat` y `frac-baja-cohete` (0.43 y 0.62, calibrados).

### 3.3 Breeds y variables propias
```
breed [ satelites satelite ]   breed [ cohetes cohete ]   breed [ fragmentos fragmento ]
turtles-own [ capa ]
```
- Todas las tortugas tienen `capa` (de 0 a 36).
- **satelites** tienen además:
  - `activo?`: si funciona.
  - `edad`.
  - `cumple?`: si cumplirá la regla de desorbitar al morir.
  - `anios-muerto` y `plazo-caida`: cuánto lleva muerto y en cuántos años debe caer si cumple.
- **cohetes** tienen `edad`.
- **fragmentos** tienen `origen`: "explosion", "choque" o "asat".

> La variable de patch se llama `num-capa` y no `capa` porque NetLogo **no permite** que una variable de tortuga y una de patch se llamen igual.

### 3.4 `patches-own`
Cada patch guarda los datos de su capa:
- `altitud-km`: punto medio de la capa (225, 275, … km).
- `volumen`: V = 4π(6371 + h)² · 50 km³, la cáscara esférica de 50 km de grosor.
- `vida-orbital`: τ(h) = tau400 · e^((h − 400)/hs). Da 1.5 años a 400 km y unos 150 a 800 km.
- `prob-caida` = 1 − e^(−1/τ): probabilidad de que un objeto muerto caiga este año.
- `prob-caida-frag`: lo mismo, pero con τ × frag-factor, porque un fragmento cae antes que un satélite.

Se calculan una sola vez en `setup` para no repetir la cuenta en cada tick.

### 3.5 `setup`
1. `clear-all` borra todo.
2. Fija las constantes (segundos por año, velocidad y fracciones bajas).
3. `aplicar-escenario` mueve los sliders de política según el chooser.
4. Calcula `anio-final`.
5. `configurar-capas` y `cargar-datos`.
6. `anio` = 1956, para que el primer `go` simule 1957.
7. `reset-ticks` arranca el contador y dibuja los gráficos vacíos.

### 3.6 `aplicar-escenario`
Toma los 2 primeros caracteres del chooser (`substring escenario 0 2`) y con eso pone `cumplimiento`, `plazo`, `remocion` y los lanzamientos futuros:

| Escenario | cumplimiento | plazo | remoción | sat/año |
|---|---|---|---|---|
| E0 | 0 | 25 | 0 | 4000 |
| E1 | 0.9 | 25 | 0 | 4000 |
| E2 | 0.9 | 5 | 0 | 4000 |
| E3 | 0.9 | 5 | 5 | 4000 |
| E4 | 0.9 | 5 | 0 | 10000 |

Con **"Personalizado"** no entra a ningún `if` y deja los sliders como están. Eso es lo que permite que BehaviorSpace varíe `remocion` o `lanz-sat-futuro` a mano.

### 3.7 `configurar-capas`
- **Filas 0 a 35:** altitud = 225 + 50·pycor y τ con la fórmula. El color va de azul oscuro (abajo) a un poco más claro (arriba).
- **Fila 36 (más de 2000 km, incluye GEO):** τ = 10⁹ años, o sea que prácticamente nunca cae. Va en violeta.
- El volumen y las probabilidades de caída se calculan para todas las filas.
- Las capas 11 a 13 (750–900 km) se pintan distinto porque son la banda más peligrosa.
- Pone etiquetas de altitud cada 4 filas.
- `set filas map [ c -> patches with [ pycor = c ] ] range 37` arma la lista de filas de patches.

### 3.8 `cargar-datos`
- **Lanzamientos:** de `altas_y_reingresos_por_anio.csv` guarda `[anio, altas_carga_util, altas_cuerpos_cohete]`. `but-first` quita la fila de encabezados.
- **Curva real:** de `objetos_en_orbita_por_anio.csv` guarda `[anio, satélites, cohetes, fragmentos, total]`. **Solo se usa para comparar**: nunca entra al modelo (regla de oro de la guía).
- **Eventos:**
  - Recorre `eventos_fragmentacion.csv` y **salta los choques** (`if not member? "hoque" causa`, que detecta "Choque"), porque los choques los genera el modelo.
  - Saca la altura media del rango, por ejemplo "845-865" → 855 km.
  - Con `capa-de-altitud` calcula la capa y la guarda como `[anio, capa, fragmentos, tipo]`. El tipo es "asat" si la causa dice ASAT y "explosion" en los demás casos.
- **Reparto por altitud:**
  - Suma por capa las columnas de satélites activos, satélites inactivos y cohetes de `distribucion_altitud_actual.csv`. Lo que está por debajo de 200 km va a la capa 0; lo que está por encima de 2000 km o no tiene datos va a la capa 36.
  - `normalizar` divide cada valor por el total, así cada lista suma 1.
  - `reparto-sat-nuevo` sale de los activos de hoy, con el pico de Starlink en 450–500 km.
  - `reparto-sat-antiguo` es 43 % `reparto-bajo` (uniforme entre 200 y 350 km) más 57 % el reparto de los satélites inactivos.
  - `reparto-cohete` es 62 % bajo más 38 % el reparto de los cohetes de hoy.
  - `mezclar f a b` hace `f·a + (1−f)·b` elemento por elemento.

### 3.9 `go` (1 tick = 1 año)
```
if anio >= anio-final [ stop ]
set anio anio + 1
lanzar  explosiones  choques  fin-de-vida  remocion-activa  caida-atmosferica  mover  registrar
tick
```
Es el mismo orden del documento de diseño y del prototipo en Python. Cuando llega al año final hace `stop`: el botón forever se apaga y BehaviorSpace termina la corrida.

### 3.10 `lanzar`
- **Hasta 2026:** busca la fila del año en `tabla-lanzamientos`.
- **Desde 2027:** usa los sliders `lanz-sat-futuro` y `lanz-cohete-futuro`.
- **Cantidad de tortugas:** se crean `n-sat / escala` satélites. Con 3995 satélites y escala 10 salen 399.5 tortugas, y `redondeo-azar` decide si son 399 o 400 (con 50 % cada uno). Así en promedio se respeta el número exacto.
- **Capa:** cada tortuga sortea su capa con `sortear-capa`, usando `reparto-sat-nuevo` desde 2019 y `reparto-sat-antiguo` antes. Los satélites nacen activos (verdes) y los cohetes en naranja.

### 3.11 `explosiones`
- **Cohetes viejos:**
  - Cada cohete real genera en promedio `frag-expl` = 0.2 fragmentos por año. Desde 1995 se multiplica por `pasivacion` = 0.44, porque se empezaron a vaciar los tanques.
  - Una tortuga-cohete vale `escala` cohetes y genera `escala·tasa` fragmentos reales, que son `tasa` tortugas-fragmento. Por eso cada cohete hace `random-poisson tasa`.
  - `hatch-fragmentos k [...]` crea los fragmentos junto al cohete. El cohete **no** desaparece.
- **Eventos del CSV:** en su año se crean `fragmentos / escala` tortugas en su capa. Por ejemplo, Fengyun-1C crea 3532/10 ≈ 353 tortugas en la capa 13 en 2007.

### 3.12 `choques`: el corazón del modelo
Para cada capa `c` de 0 a 35 (la capa alta no choca):
1. Cuenta en esa fila los satélites activos (`n-act`), los objetos grandes muertos (satélites muertos más cohetes, `n-muertos`) y los fragmentos.
2. Calcula los objetos grandes "efectivos": `n-muertos + (1 − evasion)·n-act`. Los activos cuentan solo 1 % porque esquivan. Todo se multiplica por `escala` para pasarlo a objetos reales: I y F.
3. Calcula los choques esperados por año, según la teoría cinética de gases (la idea del método CUBE de la NASA):
   **λ = (½·I² + f-letal·I·F) · σ · v / V · segundos-por-año**
   - ½·I²: choques entre dos objetos grandes (pares).
   - f-letal·I·F: choques entre un grande y un fragmento capaz de destruirlo.
   - σ·v/V: probabilidad por segundo de que un par se cruce. Se multiplica por los segundos del año.
4. El número real de choques es `random-poisson λ`. Por cada choque:
   - Elimina un objeto grande de la capa: si es muerto o activo se sortea según su peso.
   - Crea `n-col / escala` = 100 tortugas-fragmento de origen "choque".
   - Suma 1 a `choques-anio`.

> **Pregunta típica de la defensa:** "¿por qué no chocan cuando se tocan?" Porque un patch representa miles de km³ y la distancia en pantalla no es real. La probabilidad por capa sí lo es.

### 3.13 `fin-de-vida`
- **Qué regla rige:** hasta 2026 se usa `cumplimiento-historico` con plazo 25; desde 2027, los sliders de política.
- **Muerte:** cada satélite activo envejece y muere con probabilidad `1 / vida-util` (1/7). Al morir se pone gris.
- **Regla de desorbitar:** con probabilidad `cumplimiento` queda `cumple? = true` (gris claro) y se le asigna `plazo-caida = 1 + random plazo`, es decir un año al azar entre 1 y `plazo`. Así "cae dentro del plazo como máximo".
- **Si no cumple:** queda como basura y solo lo baja la atmósfera.

### 3.14 `remocion-activa`
Solo funciona desde 2027. Cada año retira `remocion / escala` tortugas:
1. Junta los objetos grandes muertos de la órbita baja (`candidatos`).
2. Ordena las capas que tienen candidatos por cantidad total de objetos (`sort-by`).
3. Elimina uno de la capa más llena.

### 3.15 `caida-atmosferica`
- **Satélites muertos:** caen con probabilidad `prob-caida` de su patch. Si cumplen la regla, además cuentan `anios-muerto` y desaparecen al llegar a `plazo-caida`.
- **Cohetes:** caen con `prob-caida`.
- **Fragmentos:** caen con `prob-caida-frag`, que es más alta.
- **Satélites activos:** **no caen**, porque corrigen su órbita.

Las tortugas leen `prob-caida` directamente porque una tortuga puede leer las variables del patch donde está.

### 3.16 `mover`
Es solo visual: `fd (0.2 + 0.04·(36 − capa))`, así que las capas bajas van más rápido, como en la realidad. El mundo da la vuelta en X; en Y no se mueven porque el heading es 90.

### 3.17 `registrar`
Busca el año en `tabla-real`. Si hay dato, guarda `total-real` y calcula `error-pct = 100·(simulado − real)/real`. Si no hay dato (después de 2026), deja `total-real = -1` y el monitor muestra "n/d".

### 3.18 Auxiliares
- `ubicar c`: pone la tortuga en su capa, con una X al azar y una Y dentro de la fila (c ± 0.4), mirando a la derecha.
- `preparar-fragmento c tipo`: forma de punto, tamaño chico, color según el origen y un poco de dispersión en X.
- `crear-fragmentos c n tipo`: crea `n` fragmentos en la capa `c`. Lo usan los choques y los eventos.
- `sortear-capa reparto`: saca un número al azar entre 0 y 1 y va sumando las probabilidades capa por capa hasta pasarlo (método de la ruleta).
- `redondeo-azar x`: redondeo estocástico. 2.3 da 2 con probabilidad 0.7 y 3 con probabilidad 0.3, así el promedio queda exacto.
- `capa-de-altitud h`: convierte km a número de capa.

### 3.19 Reporteros
Todos multiplican por `escala` para devolver **objetos reales**:
- `total`, `activos`, `sat-muertos`, `n-satelites`, `n-cohetes`, `n-fragmentos`: los conteos.
- `frag-750-900`: fragmentos en las capas 11 a 13, el indicador de Kessler.
- `objetos-capa c`: objetos en la capa `c`, para el histograma.
- `fin?`: si ya se llegó al año final.
- `error-texto`: el error para el monitor.

Son los que se ponen en BehaviorSpace.

---

## 4. Qué revisar al probarlo

1. Con `validacion?` en On, setup y go: el total de 2026 debe dar **cerca de 35 000**. En el prototipo de Python con estas reglas da unos 36 800.
2. En el gráfico 1, la línea naranja (simulada) debe seguir a la azul (real), con el salto de 2007 (Fengyun-1C).
3. Los satélites deben concentrarse en 450–550 km desde 2019 (Starlink).
4. Con `validacion?` en Off y E0 frente a E2, E2 debe terminar con menos objetos en 2100.

---

## 5. Código completo (pestaña Code)

Copia todo este bloque en la pestaña **Code**:

```netlogo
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
```
