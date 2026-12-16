# Informe — Del código imperativo al código funcional

**Estudiante:** Joseph Anthony Gonzalez Perero  
**Asignatura:** Programación Funcional — UPSE  
**Escenario:** Opción A — Procesamiento de ventas  

## 1. Definición del problema y reglas de negocio
El sistema procesa registros de ventas (`id_venta`, `categoria`, `precio_unitario`, `cantidad`, `estado`) bajo las siguientes reglas de negocio aplicadas de forma idéntica en ambas implementaciones:
1. **Filtrado de registros:** descarta registros inválidos (`precio_unitario <= 0`, `cantidad <= 0`, categoría vacía) o no completados (`estado != "COMPLETADA"`).
2. **Descuentos por categoría y umbral:** aplica descuentos según categoría y subtotal (`precio_unitario * cantidad`):
   - `Electronica`: 10% desde subtotal `>= $100.0`.
   - `Hogar`: 8% desde subtotal `>= $80.0`.
   - `Ropa`: 12% desde subtotal `>= $60.0`.
   - `Libros`: 5% desde subtotal `>= $40.0`.
3. **Impuesto y filtro de monto mínimo:** calcula IVA del 15% sobre `(subtotal - descuento)` y conserva ventas con total mayor o igual a `$20.0`.
4. **Consolidación:** agrega el total de ingresos, total de unidades, total de impuestos y el desglose por categoría sin modificar la colección original.

## 2. Conceptos funcionales implementados
- **Funciones puras:** `es_venta_valida`, `calcular_descuento_puro`, `_acumular_estado`.
- **Inmutabilidad:** no se muta la lista de entrada ni los diccionarios de ventas; cada etapa produce nuevos valores o estructuras.
- **Funciones de orden superior:** `crear_filtro_umbral`, `componer`.
- **`map`, `filter`, `reduce`:** transformación, filtrado y reducción acumulada sobre el flujo de ventas.
- **Closures:** `crear_calculadora_impuesto(tasa_iva)` y `crear_filtro_umbral(monto_minimo)` encapsulan parámetros de configuración sin depender de estado global mutable.
- **Generadores:** `flujo_ventas_perezoso` con `yield` para evaluación bajo demanda.
- **Composición de funciones:** `componer` encadena funciones para construir el pipeline de procesamiento.

## 3. Casos de prueba y validación de equivalencia (Fase 04)
Todos los casos se ejecutaron comprobando equivalencia numérica y conservación intacta de los datos originales:
- **CP-01 (Colección vacía `[]`):** resultado esperado y obtenido: `0` unidades, `0.0` ingresos y `0.0` impuestos en ambas implementaciones (`OK: True`).
- **CP-02 (1 registro válido):** `Libros`, `2 x $50.0` -> subtotal `100.0`, descuento `5.0` (5%), base imponible `95.0`, IVA `14.25` (15%), total `109.25` en ambas versiones (`OK: True`).
- **CP-03 (Valor límite en regla de negocio):** `Electronica`, `2 x $50.0` (subtotal exacto `100.0`) -> aplica `10%` de descuento (`10.0`), base `90.0`, IVA `13.5`, total `103.5` en ambas versiones (`OK: True`).
- **CP-04 (Registros inválidos y anulados):** ignora ventas con precio negativo (`-10.0`), cantidad cero (`0`) o estado `ANULADA`, procesando únicamente el registro válido de `Hogar` (`OK: True`).
- **CP-05 (Lote de 500 registros):** equivalencia confirmada (`OK: True`, ingresos consolidados `773066.9875`) y lista original sin alteraciones.

## 4. Condiciones experimentales y resultados (Fases 04 y 05)
- **Equipo:** sistema operativo Windows, procesador de 4 núcleos lógicos, Python `3.15.0rc1` (RAM no consultada en consola durante la corrida).
- **Metodología y herramientas:** medición de tiempo con `time.perf_counter()` (promedio de 3 repeticiones por escenario, excluyendo generación de datos e impresión) y medición de memoria con `tracemalloc` (pico de memoria asignada por Python), verificando equivalencia en cada volumen (`100` a `1,000,000` de registros).
- **Limitaciones de la medición:** `tracemalloc` mide asignaciones de memoria gestionadas por el asignador de Python (no el RSS total del proceso ni la memoria nativa externa), y ejecutar tiempo y memoria en el mismo script puede introducir ligera variación entre corridas.

### Tabla consolidada (`06_Resultados/Mediciones.csv`)

| Registros | Tiempo Imperativo (ms) | Tiempo Funcional (ms) | Memoria Imperativa (MB) | Memoria Funcional (MB) | Equivalencia |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `100` | `0.0752` | `0.1595` | `0.0001` | `0.0025` | `True` |
| `1,000` | `0.5251` | `1.4156` | `0.0001` | `0.0025` | `True` |
| `10,000` | `5.2351` | `14.1375` | `0.0001` | `0.0025` | `True` |
| `100,000` | `51.5751` | `138.3512` | `0.0001` | `0.0025` | `True` |
| `1,000,000` | `531.7624` | `1399.7374` | `0.0001` | `0.0025` | `True` |

- **Gráficos generados:** `06_Resultados/Graficos/tiempo_ejecucion.png` y `06_Resultados/Graficos/consumo_memoria.png`.

### Experimento complementario: evaluación inmediata vs. evaluación perezosa (Fase 05)
En la implementación funcional, la evaluación perezosa con generadores (`yield`) produce y encadena elementos bajo demanda hasta que la operación terminal (`reduce`) consume el flujo completo, evitando materializar listas intermedias grandes entre cada etapa. En contraste, la evaluación inmediata construye colecciones intermedias completas en memoria antes de pasar a la siguiente operación, lo que incrementa el uso de memoria y el tiempo de asignación cuando el volumen crece. Ambas estrategias deben arrojar el mismo resultado consolidado al consumir por completo los datos de entrada.

## 5. Respuestas de análisis y reflexión (Sección 06)
1. **Diferencias entre implementación imperativa y funcional:** la versión imperativa expresa cómo se ejecuta el proceso paso a paso mediante bucles, condicionales y acumuladores mutables; la versión funcional expresa qué transformaciones se aplican a los datos mediante funciones puras, composición, `map`/`filter`/`reduce` y generadores sin mutar la entrada.
2. **Tiempos de ejecución y condiciones:** en este experimento, ambos enfoques escalaron de forma lineal con el volumen de registros, pero la implementación imperativa fue más rápida en tiempo bruto (`531.7624 ms` frente a `1399.7374 ms` en `1,000,000` de registros) debido a que evita la sobrecarga de llamadas adicionales y funciones de orden superior. El enfoque funcional puede ser conveniente cuando se optimiza el pipeline o cuando la claridad compositiva y el paralelismo/modularidad compensan esa diferencia.
3. **Consumo de memoria:** en las mediciones con `tracemalloc`, ambos paradigmas mostraron valores bajos y estables (`0.0001 MB` en imperativo y `0.0025 MB` en funcional), con una ligera diferencia constante a favor del imperativo por el menor overhead de objetos/iteradores auxiliares durante la ejecución instrumentada.
4. **Contribución de la inmutabilidad a reducir errores:** al no modificar la lista original ni sus diccionarios, se evitan efectos colaterales ocultos, mutaciones accidentales en medio del pipeline y errores difíciles de rastrear cuando distintos módulos o pruebas reutilizan los mismos datos.
5. **Ventajas de las funciones puras:** al depender solo de sus argumentos y no tener efectos secundarios, son predecibles, fáciles de probar de forma aislada y sencillas de razonar o reutilizar en distintos puntos del sistema.
6. **Problema resuelto mediante closures:** los closures (`crear_calculadora_impuesto` y `crear_filtro_umbral`) permiten generar funciones especializadas con parámetros fijos (como tasa de IVA o umbral mínimo) sin recurrir a variables globales ni duplicar lógica para cada configuración.
7. **Evaluación inmediata vs. evaluación perezosa:** la evaluación inmediata materializa resultados intermedios en cada paso, mientras que la evaluación perezosa genera elementos a medida que se solicitan; la perezosa ahorra memoria intermedia en flujos grandes, siempre que se considere que el generador se consume al iterarlo.
8. **Mantenibilidad:** descomponer las reglas de negocio en funciones pequeñas y componibles facilita modificar una regla específica (por ejemplo, un porcentaje de descuento o un umbral) sin alterar toda la estructura de un bucle grande, siempre que la cadena de funciones se mantenga legible y bien documentada.
9. **Escenarios profesionales para programación funcional:** es especialmente útil en pipelines de datos (ETL), motores de reglas o tarificación/impuestos, procesamiento de streams o eventos y cálculos financieros/analíticos donde la trazabilidad y la ausencia de efectos secundarios son críticas.
10. **Conveniencia de combinar paradigmas:** sí, combinarlos es una práctica habitual y efectiva: usar funciones puras y flujos declarativos en el núcleo de transformación de datos y mantener un estilo imperativo en las fronteras del sistema (lectura/escritura de archivos, configuración, coordinación o reporte de resultados).