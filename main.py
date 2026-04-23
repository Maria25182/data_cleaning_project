"""
main.py
-------
Punto de entrada para ejecutar el pipeline de limpieza de datos.
"""

import pandas as pd
from pathlib import Path
from src.cleaner import DataCleaner

# ── Rutas ─────────────────────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).parent
INPUT_CSV  = BASE_DIR / "data" / "dataset_entrada.csv"
OUTPUT_CSV = BASE_DIR / "output" / "dataset_limpio.csv"
REPORT_JSON = BASE_DIR / "output" / "reporte_limpieza.json"

OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)


def main():
    print("=" * 55)
    print("  PIPELINE DE LIMPIEZA DE DATOS")
    print("=" * 55)

    # 1. Cargar dataset
    df = pd.read_csv(INPUT_CSV)
    print(f"\n[✔] Dataset cargado: {len(df)} registros  |  {INPUT_CSV.name}")

    # 2. Ejecutar limpieza
    cleaner = DataCleaner(df)
    df_limpio = cleaner.run()

    # 3. Guardar resultados
    cleaner.guardar_dataset(OUTPUT_CSV)
    cleaner.guardar_reporte(REPORT_JSON)

    # 4. Resumen en consola
    report = cleaner.get_report()
    print(f"[✔] Limpieza completada")
    print(f"\n{'─' * 55}")
    print(f"  Registros iniciales : {report['total_registros_iniciales']}")
    print(f"  Registros finales   : {report['total_registros_finales']}")
    print(f"  Registros eliminados: {report['registros_eliminados_total']}")
    print(f"{'─' * 55}")
    for key, val in report["reglas_aplicadas"].items():
        print(f"\n  [{key}]  {val['descripcion']}")
        for k, v in val.items():
            if k != "descripcion":
                print(f"    • {k}: {v}")

    print(f"\n[✔] Dataset limpio  → {OUTPUT_CSV}")
    print(f"[✔] Reporte JSON    → {REPORT_JSON}")
    print("=" * 55)


if __name__ == "__main__":
    main()
