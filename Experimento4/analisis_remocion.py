# Experimento 3: Remocion activa (0, 20, 50 y 100 objetos por anio)
# Pregunta: cuanta limpieza hace falta?
# Uso: python Experimento4/analisis_remocion.py
# Entrada: RESULTADOS/basuraespacial 4-remocion-table.csv  (BehaviorSpace, 20 corridas por nivel)
# Salidas en Experimento4/resultados/:
#   remocion_resumen_2100.csv   -> objetos y fragmentos en 2100 por nivel
#   remocion_pendientes.csv     -> si la curva sigue creciendo en 2070-2100
#   remocion_rendimiento.csv    -> cuanto se evita por cada objeto retirado
#   remocion_mann_whitney.csv   -> cada nivel contra 0
#   grafico_remocion.png

import os
import math
import random
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats


class AnalisisRemocion:

    def __init__(self, ruta_csv, carpeta_salida):
        self.ruta_csv = ruta_csv
        self.carpeta_salida = carpeta_salida
        self.niveles = [0, 20, 50, 100]
        self.objetivos = ["750-1000 km", "capas mas llenas"]
        self.anio_inicio_remocion = 2027      # el modelo empieza a retirar en 2027
        self.anio_final = 2100
        self.inicio_tramo_final = 2070        # ventana para ver si la curva sigue creciendo
        self.alfa = 0.05
        self.variables = ["total", "n-fragmentos", "frag-750-900", "choques-acum", "choques-2070-2100"]
        self.datos = None
        self.final = None

    def cargar(self):
        # BehaviorSpace pone 6 lineas de encabezado antes de la tabla
        self.datos = pd.read_csv(self.ruta_csv, skiprows=6)
        self.datos = self.datos.rename(columns={"[run number]": "corrida"})
        # Fila del ultimo anio de cada corrida
        self.final = self.datos[self.datos["anio"] == self.anio_final].copy()
        # Choques de las ultimas decadas = acumulado en 2100 - acumulado en 2070
        en_2070 = self.datos[self.datos["anio"] == self.inicio_tramo_final][["corrida", "choques-acum"]]
        en_2070 = en_2070.rename(columns={"choques-acum": "choques-2070"})
        self.final = self.final.merge(en_2070, on="corrida")
        self.final["choques-2070-2100"] = self.final["choques-acum"] - self.final["choques-2070"]
        os.makedirs(self.carpeta_salida, exist_ok=True)

    def corridas(self, objetivo, nivel):
        # Filas de 2100 de un objetivo y un nivel de remocion
        filtro = (self.final["objetivo-remocion"] == objetivo) & (self.final["remocion"] == nivel)
        return self.final[filtro]

    def intervalo_95(self, valores):
        # Media e intervalo de confianza del 95 % con la t de Student
        n = len(valores)
        media = np.mean(valores)
        error = np.std(valores, ddof=1) / math.sqrt(n)
        t = stats.t.ppf(0.975, n - 1)
        return media, media - t * error, media + t * error

    def resumen_2100(self):
        # Pregunta 1: objetos y fragmentos en 2100 para cada nivel
        filas = []
        for objetivo in self.objetivos:
            for nivel in self.niveles:
                grupo = self.corridas(objetivo, nivel)
                fila = {"objetivo": objetivo, "remocion_por_anio": nivel, "corridas": len(grupo)}
                for variable in self.variables:
                    media, inferior, superior = self.intervalo_95(grupo[variable])
                    fila[variable + "_media"] = round(media)
                    fila[variable + "_ic95_inf"] = round(inferior)
                    fila[variable + "_ic95_sup"] = round(superior)
                filas.append(fila)
        tabla = pd.DataFrame(filas)
        tabla.to_csv(os.path.join(self.carpeta_salida, "remocion_resumen_2100.csv"), index=False)
        return tabla

    def pendientes(self):
        # Pregunta 2: desde cuanta remocion se estabiliza?
        # Por cada corrida se ajusta una recta a 2070-2100. Si el IC 95 % de la pendiente
        # queda entero por encima de 0, la curva sigue creciendo.
        tramo = self.datos[self.datos["anio"] >= self.inicio_tramo_final]
        filas = []
        for objetivo in self.objetivos:
            for nivel in self.niveles:
                grupo = tramo[(tramo["objetivo-remocion"] == objetivo) & (tramo["remocion"] == nivel)]
                for variable in ["frag-750-900", "total"]:
                    lista_pendientes = []
                    for corrida in grupo["corrida"].unique():
                        una = grupo[grupo["corrida"] == corrida]
                        recta = stats.linregress(una["anio"], una[variable])
                        lista_pendientes.append(recta.slope)
                    media, inferior, superior = self.intervalo_95(lista_pendientes)
                    filas.append({
                        "objetivo": objetivo, "remocion_por_anio": nivel, "variable": variable,
                        "pendiente_media_por_anio": round(media, 1),
                        "ic95_inf": round(inferior, 1), "ic95_sup": round(superior, 1),
                        "sigue_creciendo": "si" if inferior > 0 else "no"})
        tabla = pd.DataFrame(filas)
        tabla.to_csv(os.path.join(self.carpeta_salida, "remocion_pendientes.csv"), index=False)
        return tabla

    def rendimiento(self):
        # Pregunta 3: cuanto se evita por cada objeto retirado
        anios_remocion = self.anio_final - self.anio_inicio_remocion + 1   # 2027-2100 = 74 anios
        filas = []
        for objetivo in self.objetivos:
            base = self.corridas(objetivo, 0)
            for nivel in self.niveles[1:]:
                grupo = self.corridas(objetivo, nivel)
                retirados = nivel * anios_remocion
                fila = {"objetivo": objetivo, "remocion_por_anio": nivel, "objetos_retirados_2027_2100": retirados}
                for variable in self.variables:
                    evitados = base[variable].mean() - grupo[variable].mean()
                    fila[variable + "_evitados"] = round(evitados, 1)
                    fila[variable + "_evitados_por_retirado"] = round(evitados / retirados, 3)
                filas.append(fila)
        tabla = pd.DataFrame(filas)
        tabla.to_csv(os.path.join(self.carpeta_salida, "remocion_rendimiento.csv"), index=False)
        return tabla

    def mann_whitney(self):
        # Pregunta 4: cada nivel contra 0 (prueba de dos colas)
        # Bonferroni: son 3 comparaciones por objetivo, alfa corregido = 0.05 / 3
        alfa_corregido = self.alfa / (len(self.niveles) - 1)
        filas = []
        for objetivo in self.objetivos:
            base = self.corridas(objetivo, 0)
            for nivel in self.niveles[1:]:
                grupo = self.corridas(objetivo, nivel)
                for variable in self.variables:
                    prueba = stats.mannwhitneyu(base[variable], grupo[variable], alternative="two-sided")
                    media_base = base[variable].mean()
                    media_nivel = grupo[variable].mean()
                    cambio = (media_nivel - media_base) / media_base * 100 if media_base != 0 else float("nan")
                    filas.append({
                        "objetivo": objetivo, "remocion_por_anio": nivel, "variable": variable,
                        "media_sin_remocion": round(media_base, 1), "media_con_remocion": round(media_nivel, 1),
                        "cambio_pct": round(cambio, 1), "U": prueba.statistic, "p_valor": prueba.pvalue,
                        "significativo_0.05": "si" if prueba.pvalue < self.alfa else "no",
                        "significativo_bonferroni": "si" if prueba.pvalue < alfa_corregido else "no"})
        tabla = pd.DataFrame(filas)
        tabla.to_csv(os.path.join(self.carpeta_salida, "remocion_mann_whitney.csv"), index=False)
        return tabla

    def graficar(self, resumen):
        # Fragmentos en 750-900 km por anio: promedio de las 20 corridas y su IC 95 %
        colores = {0: "#9c9c9c", 20: "#257de0", 50: "#257de0", 100: "#257de0"}
        opacidades = {0: 1.0, 20: 0.4, 50: 0.7, 100: 1.0}
        figura, ejes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
        for i in range(len(self.objetivos)):
            objetivo = self.objetivos[i]
            eje = ejes[i]
            etiquetas = []
            for nivel in self.niveles:
                grupo = self.datos[(self.datos["objetivo-remocion"] == objetivo) &
                                   (self.datos["remocion"] == nivel) & (self.datos["anio"] >= 2000)]
                por_anio = grupo.groupby("anio")["frag-750-900"]
                media = por_anio.mean()
                error = por_anio.std() / math.sqrt(por_anio.count().iloc[0]) * 2.09
                eje.plot(media.index, media.values, color=colores[nivel], alpha=opacidades[nivel], linewidth=2)
                eje.fill_between(media.index, media - error, media + error, color=colores[nivel], alpha=0.12)
                etiquetas.append([media.iloc[-1], f"{nivel}/anio: {media.iloc[-1]:,.0f}".replace(",", ".")])
            # Separar las etiquetas del final para que no se pisen (minimo 300 fragmentos entre ellas)
            etiquetas.sort(key=lambda e: e[0])
            for j in range(1, len(etiquetas)):
                if etiquetas[j][0] - etiquetas[j - 1][0] < 300:
                    etiquetas[j][0] = etiquetas[j - 1][0] + 300
            for posicion_y, texto in etiquetas:
                eje.text(2101, posicion_y, texto, va="center", fontsize=9, color="#191919")
            eje.axvline(self.anio_inicio_remocion, color="#666666", linestyle="--", linewidth=1)
            eje.set_title("Retirando en " + objetivo, fontsize=11, color="#191919")
            eje.set_xlabel("Anio")
            eje.set_xlim(2000, 2125)
            eje.grid(axis="y", alpha=0.3)
            eje.spines[["top", "right"]].set_visible(False)
        ejes[0].set_ylabel("Fragmentos en 750-900 km (objetos reales)")
        ejes[0].text(self.anio_inicio_remocion + 1, ejes[0].get_ylim()[1] * 0.97, "empieza la remocion (2027)",
                     fontsize=8, color="#666666", va="top")
        figura.suptitle("Retirar desde 50 objetos/anio en 750-1000 km frena el crecimiento de fragmentos; "
                        "retirar en las capas mas llenas no sirve", fontsize=12, color="#191919")
        figura.text(0.01, 0.01, "Promedio de 20 corridas por nivel, banda = IC 95 %. Regla de 5 anios, 90 % de "
                    "cumplimiento, 4 000 satelites/anio.", fontsize=8, color="#666666")
        figura.tight_layout(rect=[0, 0.03, 1, 0.95])
        figura.savefig(os.path.join(self.carpeta_salida, "grafico_remocion.png"), dpi=150)

    def propuesta(self, pendientes, pruebas, rendimiento):
        # Nivel minimo en 750-1000 km que: (a) reduce fragmentos 750-900 con Bonferroni y (b) deja de crecer
        objetivo = "750-1000 km"
        for nivel in self.niveles[1:]:
            prueba = pruebas[(pruebas["objetivo"] == objetivo) & (pruebas["remocion_por_anio"] == nivel) &
                             (pruebas["variable"] == "frag-750-900")].iloc[0]
            pendiente = pendientes[(pendientes["objetivo"] == objetivo) & (pendientes["remocion_por_anio"] == nivel) &
                                   (pendientes["variable"] == "frag-750-900")].iloc[0]
            if prueba["significativo_bonferroni"] == "si" and pendiente["sigue_creciendo"] == "no":
                fila = rendimiento[(rendimiento["objetivo"] == objetivo) &
                                   (rendimiento["remocion_por_anio"] == nivel)].iloc[0]
                print(f"\nPROPUESTA: retirar {nivel} objetos por anio en 750-1000 km.")
                print(f"  Fragmentos en 750-900 km en 2100: {prueba['media_sin_remocion']:.0f} -> "
                      f"{prueba['media_con_remocion']:.0f} ({prueba['cambio_pct']:.0f} %), p = {prueba['p_valor']:.2g}")
                print(f"  Pendiente 2070-2100: {pendiente['pendiente_media_por_anio']} fragmentos/anio "
                      f"(IC 95 %: {pendiente['ic95_inf']} a {pendiente['ic95_sup']})")
                choques = pruebas[(pruebas["objetivo"] == objetivo) & (pruebas["remocion_por_anio"] == nivel) &
                                  (pruebas["variable"] == "choques-acum")].iloc[0]
                print(f"  Por cada objeto retirado se evitan {fila['n-fragmentos_evitados_por_retirado']:.2f} "
                      f"fragmentos (todas las alturas) y {fila['total_evitados_por_retirado']:.2f} objetos en total")
                print(f"  Choques evitados hasta 2100: {fila['choques-acum_evitados']:.1f} "
                      f"(p = {choques['p_valor']:.2f}; significativo: {choques['significativo_0.05']})")
                return nivel
        print("\nNingun nivel cumple las dos condiciones.")
        return None


if __name__ == "__main__":
    # Ir a la carpeta principal del proyecto, para que las rutas funcionen
    # sin importar desde donde se ejecute el script
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    analisis = AnalisisRemocion("RESULTADOS/basuraespacial 4-remocion-table.csv", "Experimento4/resultados")
    analisis.cargar()
    resumen = analisis.resumen_2100()
    pendientes = analisis.pendientes()
    rendimiento = analisis.rendimiento()
    pruebas = analisis.mann_whitney()
    analisis.graficar(resumen)
    pd.set_option("display.width", 200)
    print(resumen[["objetivo", "remocion_por_anio", "total_media", "frag-750-900_media", "choques-acum_media"]])
    print(pendientes[pendientes["variable"] == "frag-750-900"])
    print(pruebas[pruebas["variable"].isin(["frag-750-900", "total", "choques-acum"])][
        ["objetivo", "remocion_por_anio", "variable", "cambio_pct", "p_valor", "significativo_bonferroni"]])
    analisis.propuesta(pendientes, pruebas, rendimiento)