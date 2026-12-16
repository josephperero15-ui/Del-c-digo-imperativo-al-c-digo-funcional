import csv
import sys
import time
import tracemalloc
from pathlib import Path
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "01_Imperativo"))
sys.path.insert(0, str(ROOT / "02_Funcional"))
sys.path.insert(0, str(ROOT / "03_Generador_Datos"))

from generador import generar_ventas
from ventas_imperativo import procesar_ventas_imperativo
from ventas_funcional import (
    procesar_ventas_funcional,
    procesar_ventas_funcional_inmediato,
)

ESCENARIOS = [100, 1_000, 10_000, 100_000, 1_000_000]
REPETICIONES = 3


def medir_tiempo_ms(fn, datos) -> float:
    tiempos = []
    for _ in range(REPETICIONES):
        t0 = time.perf_counter()
        fn(datos)
        t1 = time.perf_counter()
        tiempos.append((t1 - t0) * 1000.0)
    return sum(tiempos) / len(tiempos)


def medir_memoria_mb(fn, datos) -> float:
    picos = []
    for _ in range(REPETICIONES):
        tracemalloc.start()
        fn(datos)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        picos.append(peak / (1024 * 1024))
    return sum(picos) / len(picos)


def main():
    out_dir = ROOT / "06_Resultados"
    graf_dir = out_dir / "Graficos"
    graf_dir.mkdir(parents=True, exist_ok=True)

    filas = []
    for n in ESCENARIOS:
        print(f"Ejecutando escenario de {n} registros...")
        datos = generar_ventas(n, seed=42)

        r_imp = procesar_ventas_imperativo(datos)
        r_fun = procesar_ventas_funcional(datos)
        equiv = abs(r_imp["total_ingresos"] - r_fun["total_ingresos"]) < 1e-1

        t_imp = medir_tiempo_ms(procesar_ventas_imperativo, datos)
        t_fun = medir_tiempo_ms(procesar_ventas_funcional, datos)

        m_imp = medir_memoria_mb(procesar_ventas_imperativo, datos)
        m_fun = medir_memoria_mb(procesar_ventas_funcional, datos)

        filas.append({
            "Registros": n,
            "Tiempo_Imperativo_ms": round(t_imp, 3),
            "Tiempo_Funcional_ms": round(t_fun, 3),
            "Memoria_Imperativo_MB": round(m_imp, 4),
            "Memoria_Funcional_MB": round(m_fun, 4),
            "Equivalencia": "SI" if equiv else "NO",
        })

    csv_path = out_dir / "Mediciones.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        writer.writeheader()
        writer.writerows(filas)

    # Experimento complementario (100,000 registros): Inmediata vs Perezosa
    datos_100k = generar_ventas(100_000, seed=42)
    t_inm = medir_tiempo_ms(procesar_ventas_funcional_inmediato, datos_100k)
    t_per = medir_tiempo_ms(procesar_ventas_funcional, datos_100k)
    m_inm = medir_memoria_mb(procesar_ventas_funcional_inmediato, datos_100k)
    m_per = medir_memoria_mb(procesar_ventas_funcional, datos_100k)

    print("\n--- Complementario 100,000 registros (Inmediata vs Perezosa) ---")
    print(f"Inmediata -> Tiempo: {t_inm:.3f} ms | Memoria pico: {m_inm:.4f} MB")
    print(f"Perezosa  -> Tiempo: {t_per:.3f} ms | Memoria pico: {m_per:.4f} MB")

    # Gráficos
    xs = [r["Registros"] for r in filas]

    plt.figure(figsize=(8, 5))
    plt.plot(xs, [r["Tiempo_Imperativo_ms"] for r in filas], marker="o", label="Imperativo")
    plt.plot(xs, [r["Tiempo_Funcional_ms"] for r in filas], marker="s", label="Funcional (perezoso)")
    plt.xscale("log")
    plt.xlabel("Cantidad de registros (escala log)")
    plt.ylabel("Tiempo promedio (ms)")
    plt.title("Tiempo de ejecucion vs Cantidad de registros")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(graf_dir / "tiempo_vs_registros.png", dpi=150)
    plt.close()

    plt.figure(figsize=(8, 5))
    plt.plot(xs, [r["Memoria_Imperativo_MB"] for r in filas], marker="o", label="Imperativo")
    plt.plot(xs, [r["Memoria_Funcional_MB"] for r in filas], marker="s", label="Funcional (perezoso)")
    plt.xscale("log")
    plt.xlabel("Cantidad de registros (escala log)")
    plt.ylabel("Memoria maxima trazada (MB)")
    plt.title("Consumo de memoria vs Cantidad de registros")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(graf_dir / "memoria_vs_registros.png", dpi=150)
    plt.close()


if __name__ == "__main__":
    main()