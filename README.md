# Basura espacial en órbita baja: simulación basada en agentes

## Objetivo

Determinar qué política evita que la basura en la órbita baja crezca sin control hasta 2100. El modelo se valida con la historia real (1957–2026) y luego se usa para comparar políticas (2027–2100).

## Modelo

Archivo: `basuraespacial.nlogox` (NetLogo 7.0.4).

- Espacio: 36 capas de 50 km (200–2000 km) y una capa por encima de 2000 km.
- Tiempo: 1 tick = 1 año.
- Escala: 1 tortuga = 10 objetos reales.
- Agentes: satélites (activos o muertos), etapas de cohete y fragmentos.

Cada año, en orden: lanzamientos, explosiones y fragmentaciones conocidas, choques, fin de vida de satélites y regla de desorbitar, remoción activa, caída atmosférica y registro.

Ecuaciones:

    vida orbital:  tau(h) = 1.5 * exp((h - 400) / 87) años
    caída anual:   p = 1 - exp(-1 / tau)
    choques/año:   lambda = (0.5 * I^2 + f_letal * I * F) * sigma * v / V,  sorteado con Poisson

I = objetos grandes de la capa (los activos cuentan 0,01 porque esquivan el 99 %), F = fragmentos, V = volumen de la capa, v = 10 km/s. Cada choque genera 1000 fragmentos.

| Parámetro | Valor | Origen |
|---|---|---|
| Vida útil de un satélite | 7 años | Literatura |
| Evasión de activos | 0,99 | Literatura |
| sigma | 1e-5 km² | Literatura |
| f-letal | 0,1 | Literatura |
| Fragmentos por choque | 1000 | Choques reales |
| tau a 400 km / escala de altura | 1,5 años / 87 km | Datos de reingreso |
| frag-expl | 0,2 | Calibrado |
| pasivación (desde 1995) | 0,44 | Calibrado |
| frag-factor | 0,77 | Calibrado |

## Datos (`DATOS CSV/`)

| Archivo | Uso |
|---|---|
| `altas_y_reingresos_por_anio.csv` | Entrada: lanzamientos por año (1957–2026) |
| `eventos_fragmentacion.csv` | Entrada: pruebas antisatélite y explosiones. Los choques los genera el modelo |
| `distribucion_altitud_actual.csv` | Parámetro: altura de los objetos lanzados |
| `objetos_en_orbita_por_anio.csv` | Validación. No entra a la simulación |
| `satcat.csv`, `satcat (1).csv` | Catálogos crudos (GCAT y CelesTrak) |
| `referencias_esa.csv` | Cifras de la ESA para contraste |
| `low-earth-orbits-objects/` | Our World in Data, solo gráficos |

## Experimentos (BehaviorSpace)

| Experimento | Varía | Corridas | Análisis |
|---|---|---|---|
| 1-validacion | Nada (1957–2026) | 20 | `Experimento1/` |
| 2-calibracion-cruzada | frag-expl, pasivación, frag-factor | 45 x 5 | `Experimento1/` |
| 3-escenarios | Política E0–E4 | 5 x 20 | `Experimento2/` |
| 4-remocion | Remoción 0/20/50/100 y zona | 2 x 4 x 20 | `Experimento4/` |
| 5a, 5b-sensibilidad | sigma y f-letal x0,5 y x2 | 10 | `Experimento4/` |
| 6-lanzamientos | 2000 a 10 000 satélites/año | 5 x 10 | `Experimento2/` |

| Escenario | Política desde 2027 (4000 satélites y 130 cohetes por año) |
|---|---|
| E0 | Nadie desorbita |
| E1 | Regla de 25 años, 90 % de cumplimiento (actual) |
| E2 | Regla de 5 años, 90 % |
| E3 | Regla de 5 años + remoción de 50/año en 750–1000 km |
| E4 | Regla de 5 años con 10 000 satélites/año |

## Resultados

- Validación 1957–2026 (20 corridas): R² = 0,985, RMSE ≈ 1000 objetos, MAPE desde 1980 = 8,8 %. En 2011–2026, que no se usó para calibrar, MAPE = 3,3 %. Wilcoxon 2000–2026: p = 0,13 (sin diferencia significativa). Choques hasta 2026: 1,3 en promedio (real: 1).
- Las políticas difieren significativamente (Kruskal-Wallis, p < 0,001).
- E0: unos 414 000 objetos en 2100 y crecimiento acelerado (síndrome de Kessler).
- Regla de 5 años frente a la actual: −30 % de objetos y −69 % de choques (Mann-Whitney, p < 0,001). Se mantiene con sigma y f-letal a la mitad o al doble (−68 % a −73 % de choques).
- Remoción de 50/año en 750–1000 km: −38 % de fragmentos en esa banda, que dejan de crecer. Retirar en las capas más llenas no tiene efecto.
- Lanzar 2000 satélites/año en vez de 4000: −62 % de choques. Lanzar 10 000: casi 6 veces más.
- Ninguna política estabiliza el total antes de 2100.

Propuesta: regla de 5 años con al menos 90 % de cumplimiento, remoción de 50 objetos/año en 750–1000 km y tope de lanzamientos por año.

## Cómo replicar

Requisitos: NetLogo 7.0.4 y Python 3.

    pip install pandas numpy matplotlib seaborn scipy jupyter

1. Abrir `basuraespacial.nlogox` (con `DATOS CSV/` en la misma carpeta). `validacion?` encendido corre 1957–2026; apagado corre el escenario elegido hasta 2100.
2. Experimentos: Herramientas > BehaviorSpace > elegir > Ejecutar > Table output.
3. Análisis:
   - `python Experimento1/analisis_validacion.py`
   - `python Experimento1/analisis_calibracion_cruzada.py`
   - `Experimento2/analisis_escenarios_con_resultados.ipynb`: ejecutar todas las celdas.
   - `python Experimento4/analisis_remocion.py`
   - `python Experimento4/analisis_sensibilidad.py`

El modelo es estocástico: nuevas corridas dan valores algo distintos, con las mismas conclusiones.

## Limitaciones

- Sin inclinación orbital ni ciclo solar; los objetos desaparecen de su capa en lugar de bajar de capa en capa.
- Solo objetos de más de 10 cm.
- 1000 fragmentos por choque, sin importar la masa.
- Por encima de 2000 km nada cae.
- El catálogo asigna a 1998 unos 419 satélites liberados después desde la Estación Espacial.
- Sin desorbitación antes de 2027 (cumplimiento histórico = 0).

## Estructura

    basuraespacial.nlogox   modelo y experimentos de BehaviorSpace
    DATOS CSV/              datos de entrada y de validación
    RESULTADOS/             salidas de BehaviorSpace
    Experimento1/           validación y calibración cruzada
    Experimento2/           escenarios y lanzamientos
    Experimento4/           remoción y sensibilidad
    CAPTURAS/               capturas del modelo
