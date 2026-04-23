# Pipeline de Limpieza de Datos

Proceso automatizado de limpieza y validación de datasets CSV basado en reglas de negocio predefinidas.

## Estructura del proyecto

```
data_cleaning/
├── src/
│   └── cleaner.py          # Módulo principal con las reglas de limpieza
├── tests/
│   └── test_cleaner.py     # Pruebas unitarias por regla
├── data/
│   └── dataset_entrada.csv # Dataset de prueba con errores intencionales
├── output/                 # Generado al ejecutar (dataset limpio + reporte)
├── main.py                 # Punto de entrada del pipeline
├── requirements.txt
└── README.md
```

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecución

```bash
python main.py
```

Genera:
- `output/dataset_limpio.csv` — Dataset procesado
- `output/reporte_limpieza.json` — Reporte con métricas de transformación

## Pruebas

```bash
pytest tests/ -v
```

## Reglas de negocio implementadas

| ID  | Regla                                | Estado                       |
|-----|--------------------------------------|------------------------------|
| R1  | Eliminar nulos en campos obligatorios | ✅ Implementada               |
| R2  | Normalizar textos                    | ✅ Implementada               |
| R3  | Eliminar duplicados por clave única  | ❌ **NO invocada en pipeline** |
| R4  | Validar y convertir tipos de datos   | ✅ Implementada               |
| R5  | Filtrar valores fuera de rango       | ⚠️  Parcial (solo mínimo)     |

### ⚠️ Criterios intencionalmente incumplidos

**R3 — Duplicados:** La función `eliminar_duplicados()` existe en `cleaner.py` pero **no se invoca** dentro del método `run()`. El dataset de salida conserva registros duplicados por `id`.

**R5 — Rango máximo:** Solo se filtra `monto >= 0`. El límite superior (`MAX_MONTO = 1_000_000`) está definido pero **no se aplica** en el filtro, por lo que valores como `99,999,999` permanecen en el dataset final.

## Formato del reporte JSON

```json
{
  "fecha_ejecucion": "2024-...",
  "total_registros_iniciales": 17,
  "total_registros_finales": 12,
  "registros_eliminados_total": 5,
  "reglas_aplicadas": {
    "R1_nulos_obligatorios": { ... },
    "R2_normalizacion_textos": { ... },
    "R4_conversion_tipos": { ... },
    "R5_rangos_validos": { "max_monto_aplicado": false, ... }
  }
}
```
