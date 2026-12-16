import copy
import csv
import importlib.util
import inspect
import math
import os
import platform
import sys
import time
import tracemalloc
from pathlib import Path

RAIZ = Path(__file__).resolve().parent


def cargar(nombre, ruta):
    if not ruta.exists():
        raise FileNotFoundError(f"No existe: {ruta}")
    spec = importlib.util.spec_from_file_location(nombre, str(ruta))
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def llamar_gen(fn, n):
    params = list(inspect.signature(fn).parameters.values())
    req = [
        p for p in params
        if p.default is inspect.Parameter.empty
        and p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
    ]
    return fn() if len(req) == 0 else fn(n)


def val(d, claves, defecto=0.0):
    for k in claves:
        if k in d:
            return d[k]
    return defecto


def eq(a, b):
    ing_a = val(a, ["total_ingresos", "ingresos_totales", "total"], 0.0)
    ing_b = val(b, ["total_ingresos", "ingresos_totales", "total"], 0.0)
    imp_a = val(a, ["total_impuestos", "impuestos_totales", "iva_total"], 0.0)
    imp_b = val(b, ["total_impuestos", "impuestos_totales", "iva_total"], 0.0)
    uni_a = val(a, ["total_unidades", "unidades_totales"], 0)
    uni_b = val(b, ["total_unidades", "unidades_totales"], 0)
    return (
        uni_a == uni_b
        and math.isclose(float(ing_a), float(ing_b), abs_tol=1e-2)
        and math.isclose(float(imp_a), float(imp_b), abs_tol=1e-2)
    )


def t_ms(fn, datos, reps=3):
    muestras = []
    for _ in range(reps):
        t0 = time.perf_counter()
        fn(datos)
        t1 = time.perf_counter()
        muestras.append((t1 - t0) * 1000.0)
    return sum(muestras) / len(muestras)


def m_mb(fn, datos):
    tracemalloc.start()
    fn(datos)
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return pico / (1024 * 1024)


def main():
    imp = cargar("ventas_imperativo", RAIZ / "01_Imperativo" / "ventas_imperativo.py")
    fun = cargar("ventas_funcional", RAIZ / "02_Funcional" / "ventas_funcional.py")
    g_ruta = RAIZ / "03_Generador_Datos" / "generador.py"
    if not g_ruta.exists():
        g_ruta = RAIZ / "03_Generador_Datos" / "generar_datos.py"
    gen = cargar("generador", g_ruta)

    proc_imp = getattr(imp, "procesar_ventas_imperativo", None) or getattr(imp, "procesar_imperativo")
    proc_fun = getattr(fun, "procesar_ventas_funcional", None) or getattr(fun, "procesar_funcional")
    proc_inm = getattr(fun, "procesar_ventas_inmediato", None)
    gen_fn = getattr(gen, "generar_ventas", None) or getattr(gen, "generar_datos")

    print("=== VALIDACION ===")
    casos = [
        ("CP-01 Vacio", []),
        ("CP-02 1 reg", [{"id_venta": "V-001", "categoria": "Libros", "precio_unitario": 50.0, "cantidad": 2, "estado": "COMPLETADA"}]),
        ("CP-03 Limite", [{"id_venta": "V-002", "categoria": "Electronica", "precio_unitario": 50.0, "cantidad": 2, "estado": "COMPLETADA"}]),
        (
            "CP-04 Invalidos",
            [
                {"id_venta": "V-003", "categoria": "Ropa", "precio_unitario": -10.0, "cantidad": 2, "estado": "COMPLETADA"},
                {"id_venta": "V-004", "categoria": "Ropa", "precio_unitario": 30.0, "cantidad": 0, "estado": "COMPLETADA"},
                {"id_venta": "V-005", "categoria": "Ropa", "precio_unitario": 30.0, "cantidad": 2, "estado": "ANULADA"},
                {"id_venta": "V-006", "categoria": "Hogar", "precio_unitario": 40.0, "cantidad": 1, "estado": "COMPLETADA"},
            ],
        ),
        ("CP-05 500 reg", llamar_gen(gen_fn, 500)),
    ]

    for nom, d in casos:
        c = copy.deepcopy(d)
        ri = proc_imp(d)
        rf = proc_fun(d)
        print(f"{nom} -> OK: {eq(ri, rf) and d == c} | Ingresos: {val(rf, ['total_ingresos', 'ingresos_totales', 'total'], 0.0)}")

    print("\n=== EXPERIMENTOS ===")
    print(f"Equipo: {platform.system()} | Cores: {os.cpu_count()} | Python: {platform.python_version()}")

    filas = []
    for n in [100, 1000, 10000, 100000, 1000000]:
        try:
            d = llamar_gen(gen_fn, n)
            ti = t_ms(proc_imp, d)
            tf = t_ms(proc_fun, d)
            mi = m_mb(proc_imp, d)
            mf = m_mb(proc_fun, d)
            ok = eq(proc_imp(d), proc_fun(d))
            fila = {
                "registros": n,
                "tiempo_imperativo_ms": round(ti, 4),
                "tiempo_funcional_ms": round(tf, 4),
                "memoria_imperativo_mb": round(mi, 4),
                "memoria_funcional_mb": round(mf, 4),
                "equivalencia": ok,
            }
            filas.append(fila)
            print(
                f"{n:>8} | Imp: {fila['tiempo_imperativo_ms']:>8.4f} ms ({fila['memoria_imperativo_mb']:>7.4f} MB) "
                f"| Fun: {fila['tiempo_funcional_ms']:>8.4f} ms ({fila['memoria_funcional_mb']:>7.4f} MB) | Eq: {ok}"
            )
        except MemoryError:
            print("Limite de memoria en", n)
            break

    out = RAIZ / "06_Resultados" / "Mediciones.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(
            fp,
            fieldnames=[
                "registros",
                "tiempo_imperativo_ms",
                "tiempo_funcional_ms",
                "memoria_imperativo_mb",
                "memoria_funcional_mb",
                "equivalencia",
            ],
        )
        w.writeheader()
        w.writerows(filas)

    try:
        import matplotlib.pyplot as plt

        gdir = RAIZ / "06_Resultados" / "Graficos"
        gdir.mkdir(parents=True, exist_ok=True)
        x = [r["registros"] for r in filas]

        plt.figure(figsize=(8, 5))
        plt.plot(x, [r["tiempo_imperativo_ms"] for r in filas], "o-", label="Imperativo")
        plt.plot(x, [r["tiempo_funcional_ms"] for r in filas], "s-", label="Funcional")
        plt.xscale("log")
        plt.xlabel("Registros (log)")
        plt.ylabel("Tiempo (ms)")
        plt.title("Tiempo de ejecucion")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(gdir / "tiempo_ejecucion.png", dpi=150)
        plt.close()

        plt.figure(figsize=(8, 5))
        plt.plot(x, [r["memoria_imperativo_mb"] for r in filas], "o-", label="Imperativo")
        plt.plot(x, [r["memoria_funcional_mb"] for r in filas], "s-", label="Funcional")
        plt.xscale("log")
        plt.xlabel("Registros (log)")
        plt.ylabel("Memoria (MB)")
        plt.title("Consumo de memoria")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(gdir / "consumo_memoria.png", dpi=150)
        plt.close()
        print("Graficos guardados en", gdir)
    except Exception as e:
        print("Graficos no generados:", e)

    if callable(proc_inm):
        d100 = llamar_gen(gen_fn, 100000)
        print("\n--- Complementario 100k (Inmediato vs Perezoso) ---")
        print(f"Inmediato: {t_ms(proc_inm, d100):.4f} ms | {m_mb(proc_inm, d100):.4f} MB")
        print(f"Perezoso : {t_ms(proc_fun, d100):.4f} ms | {m_mb(proc_fun, d100):.4f} MB")


if __name__ == "__main__":
    main()