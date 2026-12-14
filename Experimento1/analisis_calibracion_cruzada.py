# Experimento 2 (complemento del 1): Calibracion cruzada
# Pregunta: los parametros calibrados (frag-expl = 0.2, pasivacion = 0.44, frag-factor = 0.77)
# son los que mejor ajustan 1957-2010, y siguen ajustando bien en 2011-2026, que no se uso para elegirlos?
# Uso: python Experimento1/analisis_calibracion_cruzada.py
# Entradas:
#   RESULTADOS/opcionales/basuraespacial 2-calibracion-cruzada-table.csv -> 45 combinaciones x 5 corridas
#   DATOS CSV/objetos_en_orbita_por_anio.csv
# Salida en Experimento1/resultados/: calibracion_cruzada.csv

import os
import numpy as np
import pandas as pd


class CalibracionCruzada:

    def __init__(self, carpeta_salida):
        self.carpeta_salida = carpeta_salida
        self.parametros = ["frag-expl", "pasivacion", "frag-factor"]
        self.elegidos = (0.2, 0.44, 0.77)
        self.entrenamiento = (1957, 2010)
        self.prueba = (2011, 2026)

    def error(self, tabla, desde, hasta):
        t = tabla[(tabla["anio"] >= desde) & (tabla["anio"] <= hasta)]
        rmse = np.sqrt(np.mean((t["total"] - t["real"]) ** 2))
        t = t[t["anio"] >= 1980]   # MAPE desde 1980
        mape = np.mean(np.abs(t["total"] - t["real"]) / t["real"]) * 100
        return rmse, mape

    def ejecutar(self):
        sim = pd.read_csv("RESULTADOS/opcionales/basuraespacial 2-calibracion-cruzada-table.csv", skiprows=6)
        real = pd.read_csv("DATOS CSV/objetos_en_orbita_por_anio.csv")[["anio", "total"]].rename(columns={"total": "real"})
        promedio = sim.groupby(self.parametros + ["anio"])["total"].mean().reset_index().merge(real, on="anio")

        filas = []
        for combinacion, grupo in promedio.groupby(self.parametros):
            rmse_e, mape_e = self.error(grupo, *self.entrenamiento)
            rmse_p, mape_p = self.error(grupo, *self.prueba)
            filas.append(dict(zip(self.parametros, combinacion),
                              RMSE_1957_2010=round(rmse_e), MAPE_1957_2010=round(mape_e, 1),
                              RMSE_2011_2026=round(rmse_p), MAPE_2011_2026=round(mape_p, 1)))
        tabla = pd.DataFrame(filas).sort_values("RMSE_1957_2010").reset_index(drop=True)
        tabla.insert(0, "puesto_entrenamiento", tabla.index + 1)
        tabla["puesto_prueba"] = tabla["RMSE_2011_2026"].rank(method="min").astype(int)
        os.makedirs(self.carpeta_salida, exist_ok=True)
        tabla.to_csv(os.path.join(self.carpeta_salida, "calibracion_cruzada.csv"), index=False)

        es_elegida = np.isclose(tabla["frag-expl"], self.elegidos[0]) & \
            np.isclose(tabla["pasivacion"], self.elegidos[1]) & np.isclose(tabla["frag-factor"], self.elegidos[2])
        print("=== Calibracion cruzada: 45 combinaciones, 5 corridas cada una ===")
        print("Ordenadas por error en 1957-2010 (las 10 mejores):\n")
        print(tabla.head(10).to_string(index=False))
        print("\nCombinacion elegida:")
        print(tabla[es_elegida].to_string(index=False))
        print(f"\nCorrelacion (Spearman) entre puesto en entrenamiento y en prueba: "
              f"{tabla['puesto_entrenamiento'].corr(tabla['puesto_prueba'], method='spearman'):.2f}")


if __name__ == "__main__":
    CalibracionCruzada("Experimento1/resultados").ejecutar()
