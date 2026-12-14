# Experimento 1: Validacion
# Pregunta: el modelo reproduce la historia real (1957-2026, desde el Sputnik)?
# Uso: python Experimento1/analisis_validacion.py
# Entradas:
#   RESULTADOS/basuraespacial 1-validacion-table.csv   -> 20 corridas del modelo, 1957-2026
#   DATOS CSV/objetos_en_orbita_por_anio.csv          -> datos reales (no entran a la simulacion)
# Salidas en Experimento1/resultados/:
#   curva_promedio_vs_real.csv, metricas_ajuste.csv, validacion_resumen.csv, grafico_validacion.png

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats


class AnalisisValidacion:

    def __init__(self, carpeta_salida):
        self.carpeta_salida = carpeta_salida
        self.alfa = 0.05
        self.anio_inicio, self.anio_fin = 1957, 2026
        self.anio_mape = 1980                 # antes de 1980 hay pocos objetos y el % se dispara
        self.periodo_entrenamiento = (1957, 2010)
        self.periodo_prueba = (2011, 2026)    # validacion cruzada
        self.periodo_wilcoxon = (2000, 2026)
        self.choques_reales = 1               # Iridium 33 - Cosmos 2251 (2009)
        # columna simulada -> columna real
        self.tipos = {"total": "total",
                      "n-satelites": "satelites_carga_util",
                      "n-cohetes": "cuerpos_cohete",
                      "n-fragmentos": "fragmentos"}
        self.sim = None
        self.curva = None

    def cargar(self):
        # BehaviorSpace pone 6 lineas de encabezado antes de la tabla
        sim = pd.read_csv("RESULTADOS/basuraespacial 1-validacion-table.csv", skiprows=6)
        self.sim = sim[(sim["anio"] >= self.anio_inicio) & (sim["anio"] <= self.anio_fin)]
        real = pd.read_csv("DATOS CSV/objetos_en_orbita_por_anio.csv")
        real = real.rename(columns={v: "real_" + k for k, v in self.tipos.items()})

        # Por cada anio: promedio y desviacion de las corridas
        agrupado = self.sim.groupby("anio")
        curva = pd.DataFrame({"corridas": agrupado["total"].count()})
        for col in self.tipos:
            curva["prom_" + col] = agrupado[col].mean()
            curva["desv_" + col] = agrupado[col].std()
        curva["prom_choques-acum"] = agrupado["choques-acum"].mean()
        curva = curva.reset_index().merge(real[["anio"] + ["real_" + k for k in self.tipos]], on="anio")
        curva["banda_inf"] = curva["prom_total"] - 2 * curva["desv_total"]
        curva["banda_sup"] = curva["prom_total"] + 2 * curva["desv_total"]
        curva["dentro_banda"] = (curva["real_total"] >= curva["banda_inf"]) & (curva["real_total"] <= curva["banda_sup"])
        self.curva = curva
        os.makedirs(self.carpeta_salida, exist_ok=True)

    def metricas(self, sim, real, real_mape=None, sim_mape=None):
        # R2, RMSE y MAPE de una serie simulada contra la real
        sim, real = np.asarray(sim, float), np.asarray(real, float)
        r2 = 1 - np.sum((real - sim) ** 2) / np.sum((real - real.mean()) ** 2)
        rmse = np.sqrt(np.mean((sim - real) ** 2))
        if real_mape is None:
            real_mape, sim_mape = real, sim
        real_mape, sim_mape = np.asarray(real_mape, float), np.asarray(sim_mape, float)
        mape = np.mean(np.abs((sim_mape - real_mape) / real_mape)) * 100
        return r2, rmse, mape

    def tramo(self, desde, hasta):
        c = self.curva
        return c[(c["anio"] >= desde) & (c["anio"] <= hasta)]

    def ajuste(self):
        filas = []
        periodos = {"1957-2026 (completo)": (1957, 2026),
                    "1957-2010 (entrenamiento)": self.periodo_entrenamiento,
                    "2011-2026 (validacion cruzada)": self.periodo_prueba}
        for nombre, (desde, hasta) in periodos.items():
            t = self.tramo(desde, hasta)
            t_mape = t[t["anio"] >= self.anio_mape]
            for col in self.tipos:
                r2, rmse, mape = self.metricas(t["prom_" + col], t["real_" + col],
                                               t_mape["real_" + col], t_mape["prom_" + col])
                filas.append({"periodo": nombre, "variable": col, "R2": round(r2, 3),
                              "RMSE_objetos": round(rmse), "MAPE_pct_desde_1980": round(mape, 1),
                              "real_promedio": round(t["real_" + col].mean())})
        tabla = pd.DataFrame(filas)
        tabla.to_csv(os.path.join(self.carpeta_salida, "metricas_ajuste.csv"), index=False)
        return tabla

    def pruebas(self):
        c = self.curva
        resumen = {}
        # Porcentaje de anios en que lo real cae dentro de promedio +- 2 desviaciones
        resumen["anios_dentro_banda_pct"] = round(c["dentro_banda"].mean() * 100, 1)
        resumen["anios_dentro_banda"] = f"{int(c['dentro_banda'].sum())} de {len(c)}"
        desde_1980 = c[c["anio"] >= 1980]
        resumen["anios_dentro_banda_desde_1980_pct"] = round(desde_1980["dentro_banda"].mean() * 100, 1)

        # Wilcoxon sobre residuos (simulado - real), 2000-2026. H0: diferencia = 0
        t = self.tramo(*self.periodo_wilcoxon)
        residuos = t["prom_total"] - t["real_total"]
        w = stats.wilcoxon(residuos)
        resumen["wilcoxon_anios"] = len(t)
        resumen["wilcoxon_residuo_mediano"] = round(residuos.median())
        resumen["wilcoxon_estadistico"] = w.statistic
        resumen["wilcoxon_p"] = w.pvalue
        resumen["wilcoxon_conclusion"] = ("No hay diferencia significativa (p > 0.05)" if w.pvalue > self.alfa
                                          else "Hay diferencia significativa (p <= 0.05)")

        # Choques catastroficos acumulados hasta 2026
        choques = self.sim[self.sim["anio"] == self.anio_fin]["choques-acum"]
        resumen["choques_2026_promedio"] = round(choques.mean(), 2)
        resumen["choques_2026_desv"] = round(choques.std(), 2)
        resumen["choques_2026_min_max"] = f"{choques.min()} - {choques.max()}"
        resumen["choques_reales"] = self.choques_reales

        # Total en 2026
        fin = c[c["anio"] == self.anio_fin].iloc[0]
        resumen["total_2026_simulado"] = round(fin["prom_total"])
        resumen["total_2026_desv"] = round(fin["desv_total"])
        resumen["total_2026_real"] = int(fin["real_total"])
        resumen["error_2026_pct"] = round((fin["prom_total"] - fin["real_total"]) / fin["real_total"] * 100, 1)

        pd.Series(resumen).to_csv(os.path.join(self.carpeta_salida, "validacion_resumen.csv"), header=["valor"])
        self.curva.to_csv(os.path.join(self.carpeta_salida, "curva_promedio_vs_real.csv"), index=False)
        return resumen

    def graficar(self, r2, rmse):
        c = self.curva
        azul, naranja, tinta, gris = "#257de0", "#f47230", "#191919", "#666666"
        fig, ax = plt.subplots(figsize=(11, 6), dpi=150)
        ax.fill_between(c["anio"], c["banda_inf"], c["banda_sup"], color=azul, alpha=0.18, linewidth=0,
                        label="Banda del modelo (promedio ± 2 desv.)")
        ax.plot(c["anio"], c["prom_total"], color=azul, linewidth=2, label="Modelo (promedio de 20 corridas)")
        ax.plot(c["anio"], c["real_total"], color=naranja, linewidth=2, marker="o", markersize=3.5,
                label="Real (catálogo)")
        for anio, texto in [(2007, "ASAT China"), (2009, "Iridium-Cosmos"), (2021, "ASAT Rusia")]:
            y = c.loc[c["anio"] == anio, "real_total"].iloc[0]
            ax.annotate(texto, (anio, y), xytext=(-70, 28), textcoords="offset points", fontsize=9, color=gris,
                        arrowprops=dict(arrowstyle="-", color=gris, lw=0.8))
        ax.axvline(2010.5, color=gris, linestyle=":", linewidth=1)
        ax.text(2011, ax.get_ylim()[1] * 0.97, "validación cruzada →", fontsize=9, color=gris, va="top")
        ax.set_title(f"Objetos en órbita 1957–2026: modelo vs. realidad   (R² = {r2:.3f}, RMSE = {rmse:,.0f} objetos)",
                     fontsize=13, color=tinta, loc="left")
        ax.set_xlabel("Año", color=gris)
        ax.set_ylabel("Objetos catalogados (> 10 cm)", color=gris)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
        ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
        for lado in ["top", "right"]:
            ax.spines[lado].set_visible(False)
        for lado in ["left", "bottom"]:
            ax.spines[lado].set_color("#bbbbbb")
        ax.tick_params(colors=gris)
        ax.set_xlim(1957, 2026)
        ax.set_ylim(bottom=0)
        ax.legend(frameon=False, loc="upper left", fontsize=10)
        fig.tight_layout()
        fig.savefig(os.path.join(self.carpeta_salida, "grafico_validacion.png"))
        plt.close(fig)

    def ejecutar(self):
        self.cargar()
        ajuste = self.ajuste()
        resumen = self.pruebas()
        completo = ajuste[(ajuste["periodo"].str.startswith("1957-2026")) & (ajuste["variable"] == "total")].iloc[0]
        self.graficar(completo["R2"], completo["RMSE_objetos"])

        print("=== Experimento 1: Validacion 1957-2026 ===")
        print(f"Corridas: {self.curva['corridas'].iloc[-1]}\n")
        print(ajuste.to_string(index=False))
        print()
        for clave, valor in resumen.items():
            print(f"{clave}: {valor}")


if __name__ == "__main__":
    AnalisisValidacion("Experimento1/resultados").ejecutar()
