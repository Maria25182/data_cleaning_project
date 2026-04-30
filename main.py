```python
"""
main.py
-------
Punto de entrada para ejecutar el pipeline de limpieza de datos.
"""

import logging
import sys
from pathlib import Path

import pandas as pd

from src.cleaner import DataCleaner

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# ── Rutas ─────────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
INPUT_CSV = BASE_DIR / "data" / "dataset_entrada.csv"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_CSV = OUTPUT_DIR / "dataset_limpio.csv"
REPORT_JSON = OUTPUT_DIR / "reporte_limpieza.json"

# Asegurar existencia de directorio de salida
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    try:
        # 1. Cargar dataset
        logger.info("Iniciando pipeline de limpieza de datos")
        df = pd.read_csv(INPUT_CSV)
        logger.info(f"Dataset cargado: {len(df)} registros")

        # 2. Configurar y ejecutar limpieza
        cleaner = DataCleaner(
            dataframe=df, 
            output_csv=OUTPUT_CSV, 
            output_report=REPORT_JSON
        )
        cleaner.run()

        # 3. Mostrar resumen de resultados
        report = cleaner.get_report()
        logger.info("Pipeline de limpieza completado con éxito")
        logger.info(f"Registros iniciales: {report['total_registros_iniciales']}")
        logger.info(f"Registros finales: {report['total_registros_finales']}")
        logger.info(f"Registros eliminados: {report['registros_eliminados_total']}")

        # Detalles de reglas aplicadas
        for key, val in report["reglas_aplicadas"].items():
            logger.info(f"Regla [{key}]: {val['descripcion']}")

    except FileNotFoundError as e:
        logger.error(f"Error de archivo: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error inesperado: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
```