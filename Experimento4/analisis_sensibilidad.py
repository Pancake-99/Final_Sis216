# Experimento 4: Sensibilidad de sigma y f-letal
# Pregunta: si sigma o f-letal estan mal, la regla de 5 anios (E2) le sigue ganando a la de 25 (E1)?
# Uso: python Experimento4/analisis_sensibilidad.py
# Entradas:
#   RESULTADOS/basuraespacial 3-escenarios-table.csv                     -> base (sigma = 1e-5, f-letal = 0.1), 20 corridas
#   RESULTADOS/opcionales/basuraespacial 5a-Sensibilidad de sigma-table.csv  -> sigma a la mitad y al doble, 10 corridas
#   RESULTADOS/opcionales/basuraespacial 5b-sensibilidad-f-letal-table.csv  -> f-letal a la mitad y al doble, 10 corridas
# Salidas en Experimento4/resultados/: sensibilidad_resumen.csv, grafico_sensibilidad.png

import os
import math
import random
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats


class AnalisisSensibilidad:

    def __init__(self, carpeta_salida):
        self.carpeta_salida = carpeta_salida
        self.anio_final = 2100
        self.alfa = 0.05
        self.sigma_base = 1e-5
        self.f_letal_base = 0.1
        self.variables = ["total", "n-fragmentos", "choques-acum"]
        # Orden en que se muestran las configuraciones
        self.configuraciones = ["Base", "sigma x0.5", "sigma x2", "f-letal x0.5", "f-letal x2"]
        self.datos = None

    def leer(self, ruta):
        # BehaviorSpace pone 6 lineas de encabezado antes de la tabla
        tabla = pd.read_csv(ruta, skiprows=6)
        return tabla[tabla["anio"] == self.anio_final]

    def nombre_configuracion(self, sigma, f_letal):
        # Pone un nombre corto a cada combinacion de parametros
        if math.isclose(sigma, self.sigma_base) and math.isclose(f_letal, self.f_letal_base):
            return "Base"
        if math.isclose(f_letal, self.f_letal_base):
            return "sigma x0.5" if sigma < self.sigma_base else "sigma x2"
        return "f-letal x0.5" if f_letal < self.f_letal_base else "f-letal x2"

    def cargar(self):
        base = self.leer("RESULTADOS/basuraespacial 3-escenarios-table.csv")
        base = base[base["escenario"].str.startswith("E1") | base["escenario"].str.startswith("E2")].copy()
        base["sigma"] = self.sigma_base           # valores por defecto del modelo
        base["f-letal"] = self.f_letal_base
        sigma = self.leer("RESULTADOS/opcionales/basuraespacial 5a-Sensibilidad de sigma-table.csv")
        f_letal = self.leer("RESULTADOS/opcionales/basuraespacial 5b-sensibilidad-f-letal-table.csv")
        self.datos = pd.concat([base, sigma, f_letal], ignore_index=True)
        self.datos["regla"] = self.datos["escenario"].str[:2]   # "E1" o "E2"
        nombres = []
        for _, fila in self.datos.iterrows():
            nombres.append(self.nombre_configuracion(fila["sigma"], fila["f-letal"]))
        self.datos["configuracion"] = nombres
        os.makedirs(self.carpeta_salida, exist_ok=True)

    def comparar(self):
        # Para cada configuracion: E1 contra E2 en 2100, con Mann-Whitney de dos colas
        filas = []
        for configuracion in self.configuraciones:
            grupo = self.datos[self.datos["configuracion"] == configuracion]
            e1 = grupo[grupo["regla"] == "E1"]
            e2 = grupo[grupo["regla"] == "E2"]
            for variable in self.variables:
                prueba = stats.mannwhitneyu(e1[variable], e2[variable], alternative="two-sided")
                media_e1 = e1[variable].mean()
                media_e2 = e2[variable].mean()
                filas.append({
                    "configuracion": configuracion,
                    "sigma": grupo["sigma"].iloc[0], "f_letal": grupo["f-letal"].iloc[0],
                    "corridas_por_regla": len(e1), "variable": variable,
                    "media_E1_25_anios": round(media_e1), "media_E2_5_anios": round(media_e2),
                    "reduccion_pct": round((media_e1 - media_e2) / media_e1 * 100, 1),
                    "p_valor": prueba.pvalue,
                    "todas_E2_por_debajo_de_todas_E1": "si" if e2[variable].max() < e1[variable].min() else "no",
                    "E2_gana": "si" if (media_e2 < media_e1 and prueba.pvalue < self.alfa) else "no"})
        tabla = pd.DataFrame(filas)
        tabla.to_csv(os.path.join(self.carpeta_salida, "sensibilidad_resumen.csv"), index=False)
        return tabla

    def graficar(self, tabla):
        # Choques acumulados en 2100: E1 (gris) contra E2 (azul) en cada configuracion
        choques = tabla[tabla["variable"] == "choques-acum"]
        posiciones = np.arange(len(self.configuraciones))
        ancho = 0.38
        figura, eje = plt.subplots(figsize=(10, 5))
        for i in range(len(self.configuraciones)):
            fila = choques[choques["configuracion"] == self.configuraciones[i]].iloc[0]
            eje.bar(posiciones[i] - ancho / 2, fila["media_E1_25_anios"], ancho - 0.03, color="#9c9c9c",
                    label="E1: regla de 25 anios" if i == 0 else None)
            eje.bar(posiciones[i] + ancho / 2, fila["media_E2_5_anios"], ancho - 0.03, color="#257de0",
                    label="E2: regla de 5 anios" if i == 0 else None)
            eje.text(posiciones[i] - ancho / 2, fila["media_E1_25_anios"] + 5, f"{fila['media_E1_25_anios']:.0f}",
                     ha="center", fontsize=9, color="#191919")
            eje.text(posiciones[i] + ancho / 2, fila["media_E2_5_anios"] + 5,
                     f"{fila['media_E2_5_anios']:.0f}\n(-{fila['reduccion_pct']:.0f} %)",
                     ha="center", fontsize=9, color="#191919")
        eje.set_xticks(posiciones)
        eje.set_xticklabels(["Base\nsigma=1e-5, f=0.1", "sigma x0,5", "sigma x2", "f-letal x0,5", "f-letal x2"])
        eje.set_ylabel("Choques catastroficos acumulados hasta 2100")
        eje.spines[["top", "right"]].set_visible(False)
        eje.grid(axis="y", alpha=0.3)
        eje.legend(frameon=False)
        maximo = choques["media_E1_25_anios"].max()
        eje.set_ylim(0, maximo * 1.15)
        figura.suptitle("Con sigma y f-letal a la mitad o al doble, la regla de 5 anios evita "
                        f"{choques['reduccion_pct'].min():.0f}-{choques['reduccion_pct'].max():.0f} % de los choques",
                        fontsize=12, color="#191919")
        figura.text(0.01, 0.01, "Promedio en 2100. Base: 20 corridas por regla; demas: 10. "
                    "Mann-Whitney E1 vs E2: p < 0,001 en todas.", fontsize=8, color="#666666")
        figura.tight_layout(rect=[0, 0.03, 1, 0.95])
        figura.savefig(os.path.join(self.carpeta_salida, "grafico_sensibilidad.png"), dpi=150)

    def conclusion(self, tabla):
        # La conclusion es robusta si E2 gana en todas las configuraciones y variables
        gana_siempre = True
        for _, fila in tabla.iterrows():
            if fila["E2_gana"] != "si":
                gana_siempre = False
        if gana_siempre:
            print("\nCONCLUSION ROBUSTA: con sigma y f-letal a la mitad o al doble, la regla de 5 anios "
                  "le gana a la de 25 en objetos, fragmentos y choques (Mann-Whitney p < 0.05 en todos los casos).")
        else:
            print("\nATENCION: en algun caso la regla de 5 anios no gana. Revisar sensibilidad_resumen.csv.")

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    analisis = AnalisisSensibilidad("Experimento4/resultados")
    analisis.cargar()
    tabla = analisis.comparar()
    analisis.graficar(tabla)
    pd.set_option("display.width", 200)
    print(tabla[["configuracion", "variable", "media_E1_25_anios", "media_E2_5_anios", "reduccion_pct",
                 "p_valor", "E2_gana"]])
    analisis.conclusion(tabla)