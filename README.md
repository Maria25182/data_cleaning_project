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

## Configuración y Parámetros

El pipeline acepta los siguientes parámetros configurables:

- `MAX_MONTO`: Valor máximo permitido para el campo de monto (default: 1,000,000)
- `CAMPOS_OBLIGATORIOS`: Lista de campos que no pueden contener valores nulos
- `FORMATO_TEXTO`: Reglas de normalización de texto (minúsculas, sin espacios extras)

## Ejecución

```bash
python main.py [--max-monto VALOR] [--campos-obligatorios CAMPO1 CAMPO2]
```

Genera:
- `output/dataset_limpio.csv` — Dataset procesado
- `output/reporte_limpieza.json` — Reporte con métricas de transformación

## Orden de Ejecución de Reglas

1. R1: Eliminar nulos en campos obligatorios
2. R3: Eliminar duplicados por clave única
3. R2: Normalizar textos
4. R4: Validar y convertir tipos de datos
5. R5: Filtrar valores fuera de rango

## Reglas de negocio implementadas

| ID  | Regla                                | Estado                       |
|-----|--------------------------------------|------------------------------|
| R1  | Eliminar nulos en campos obligatorios | ✅ Implementada               |
| R2  | Normalizar textos                    | ✅ Implementada               |
| R3  | Eliminar duplicados por clave única  | ✅ Implementada               |
| R4  | Validar y convertir tipos de datos   | ✅ Implementada               |
| R5  | Filtrar valores fuera de rango       | ✅ Completamente implementada  |

## Formato del reporte JSON

```json
{
  "fecha_ejecucion": "2024-...",
  "total_registros_iniciales": 17,
  "total_registros_finales": 12,
  "registros_eliminados_total": 5,
  "reglas_aplicadas": {
    "R1_nulos_obligatorios": { 
      "campos_evaluados": ["campo1", "campo2"],
      "registros_eliminados": 3
    },
    "R3_eliminacion_duplicados": {
      "duplicados_encontrados": 2,
      "duplicados_eliminados": 2
    },
    "R2_normalizacion_textos": { 
      "campos_normalizados": ["nombre", "descripcion"] 
    },
    "R4_conversion_tipos": { 
      "conversiones_realizadas": ["str_to_int", "float_to_decimal"] 
    },
    "R5_rangos_validos": { 
      "max_monto_aplicado": true,
      "registros_fuera_de_rango_eliminados": 1
    }
  }
}
```

## Pruebas

```bash
pytest tests/ -v
```

### Cobertura de Pruebas
- Cada regla de negocio tiene pruebas unitarias específicas
- Validación de casos extremos y edge cases
- Verificación de transformaciones y filtros

## Notas Importantes

- El pipeline ahora aplica **todas las reglas** de forma secuencial
- Límite máximo de monto es efectivamente aplicado
- Duplicados son removidos usando una clave única
- Normalización de texto incluye limpieza de espacios y formato