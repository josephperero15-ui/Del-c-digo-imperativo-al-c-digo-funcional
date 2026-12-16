# Del Código Imperativo al Código Funcional - Procesamiento de Ventas

## Autor
**Gonzalez Perero Joseph Anthony** — Ingeniería de Software (UPSE)

## Temática
Opción A — Procesamiento de ventas (Python)

## Descripción
Implementación en Python de un sistema de procesamiento de ventas bajo paradigmas imperativo y funcional sobre los mismos datos sintéticos, aplicando filtrado de registros y estados, descuentos por categoría y monto mínimo, cálculo de IVA, filtro por total mínimo y consolidación por categoría, junto con pruebas de equivalencia y experimentos de rendimiento de **100 a 1.000.000 de registros**.

## Requisitos e Instalación
* Python 3.9 o superior.
* Opcional para generar gráficos PNG: `pip install matplotlib`

## Estructura del Proyecto
* `01_Imperativo/ventas_imperativo.py`: Implementación con ciclos `for`, condicionales y acumuladores mutables.
* `02_Funcional/ventas_funcional.py`: Funciones puras, inmutabilidad, closures, composición, `map`, `filter`, `reduce` y generadores.
* `03_Generador_Datos/generador.py`: Generador sintético reproducible de registros de ventas.
* `04_Pruebas/test_equivalencia.py`: Validación de equivalencia, casos borde e inmutabilidad entre ambos enfoques.
* `05_Experimentos/benchmark.py`: Benchmarks de tiempo de ejecución y consumo de memoria (100 a 1.000.000 de registros).
* `06_Resultados/`: `Mediciones.csv` y `Graficos/` (`consumo_memoria.png`, `tiempo_ejecucion.png`).
* `07_Informe_y_Foro.md` e `Informe 07.pdf`: Informe completo de análisis y reflexión individual.
* `ejecutar_todo.py`: Script automatizado para ejecutar pruebas, experimentos y generación de resultados.

## Ejecución
Para ejecutar todo el flujo automáticamente desde la raíz del proyecto:
```bash
python ejecutar_todo.py
```

O ejecutar las pruebas y experimentos por separado:
```bash
python 04_Pruebas/test_equivalencia.py
python 05_Experimentos/benchmark.py
```

## Conclusión
En este trabajo comparé los paradigmas imperativo y funcional sobre el procesamiento de ventas en Python, verificando equivalencia de resultados desde 100 hasta 1.000.000 de registros sin alterar los datos originales. En las mediciones experimentales, el enfoque imperativo obtuvo menores tiempos brutos de ejecución (**531,7624 ms** frente a **1399,7374 ms** en un millón de registros) debido a su bucle directo sin sobrecarga adicional de llamadas, mientras que ambos enfoques mantuvieron un consumo de memoria bajo y estable (**0,0001 MB** y **0,0025 MB**). La inmutabilidad y las funciones puras ayudaron a prevenir efectos secundarios y facilitaron validar la equivalencia. Por otro lado, la evaluación perezosa con generadores evita materializar colecciones intermedias completas en flujos grandes, aunque exige consumir el generador al recorrerlo y no conviene cuando se necesita reutilizar o indexar los datos repetidamente.
