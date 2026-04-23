"""
cleaner.py
----------
Módulo principal de limpieza de datos.

NOTA INTENCIONADA (simulando deuda técnica):
  - Regla 3 (eliminar duplicados) está DESACTIVADA intencionadamente.
  - Regla 5 (filtrar rangos válidos) está PARCIALMENTE implementada:
    solo filtra negativos, pero NO filtra valores superiores al máximo
    permitido (MAX_MONTO = 1_000_000 está definido pero no usado en el filtro).
"""

import pandas as pd
import json
from datetime import datetime
from pathlib import Path

# ── Configuración de reglas ───────────────────────────────────────────────────
CAMPOS_OBLIGATORIOS = ["id", "fecha"]
CLAVE_UNICA = "id"
MAX_MONTO = 1_000_000          # Definido pero NO aplicado (deuda técnica)
MIN_MONTO = 0                  # Solo se filtra el mínimo


class DataCleaner:
    """Aplica reglas de limpieza predefinidas sobre un DataFrame."""

    def __init__(self, df: pd.DataFrame):
        self.df_original = df.copy()
        self.df = df.copy()
        self.report: dict = {
            "fecha_ejecucion": datetime.now().isoformat(),
            "total_registros_iniciales": len(df),
            "total_registros_finales": None,
            "reglas_aplicadas": {},
        }

    # ── Regla 1: Eliminar nulos en campos obligatorios ────────────────────────
    def eliminar_nulos_obligatorios(self) -> None:
        """Elimina filas con valores nulos/vacíos en campos obligatorios."""
        antes = len(self.df)
        for campo in CAMPOS_OBLIGATORIOS:
            if campo in self.df.columns:
                self.df = self.df[self.df[campo].notna()]
                self.df = self.df[self.df[campo].astype(str).str.strip() != ""]
        afectados = antes - len(self.df)
        self.report["reglas_aplicadas"]["R1_nulos_obligatorios"] = {
            "descripcion": "Eliminar registros con nulos en campos obligatorios",
            "campos": CAMPOS_OBLIGATORIOS,
            "registros_eliminados": afectados,
        }

    # ── Regla 2: Normalizar textos ────────────────────────────────────────────
    def normalizar_textos(self) -> None:
        """Convierte columnas de texto a minúsculas y elimina espacios."""
        columnas_texto = self.df.select_dtypes(include=["object"]).columns.tolist()
        self.df[columnas_texto] = (
            self.df[columnas_texto]
            .apply(lambda col: col.str.strip().str.lower())
        )
        self.report["reglas_aplicadas"]["R2_normalizacion_textos"] = {
            "descripcion": "Normalizar textos (minúsculas y sin espacios)",
            "columnas_afectadas": columnas_texto,
            "registros_afectados": len(self.df),
        }

    # ── Regla 3: Eliminar duplicados ─────────────────────────────────────────
    # ⚠️  CRITERIO INCUMPLIDO INTENCIONADAMENTE
    # La regla está definida pero NO SE INVOCA en el pipeline (ver método run()).
    def eliminar_duplicados(self) -> None:
        """Elimina registros duplicados por clave única."""
        antes = len(self.df)
        self.df = self.df.drop_duplicates(subset=[CLAVE_UNICA], keep="first")
        afectados = antes - len(self.df)
        self.report["reglas_aplicadas"]["R3_duplicados"] = {
            "descripcion": "Eliminar duplicados por clave única",
            "clave": CLAVE_UNICA,
            "registros_eliminados": afectados,
        }

    # ── Regla 4: Validar y convertir tipos de datos ───────────────────────────
    def convertir_tipos(self) -> None:
        """Valida y convierte fechas y campos numéricos."""
        errores_fecha = 0
        errores_monto = 0

        # Fechas
        if "fecha" in self.df.columns:
            antes = len(self.df)
            self.df["fecha"] = pd.to_datetime(self.df["fecha"], errors="coerce")
            self.df = self.df[self.df["fecha"].notna()]
            errores_fecha = antes - len(self.df)

        # Numéricos
        if "monto" in self.df.columns:
            antes = len(self.df)
            self.df["monto"] = pd.to_numeric(self.df["monto"], errors="coerce")
            self.df = self.df[self.df["monto"].notna()]
            errores_monto = antes - len(self.df)

        self.report["reglas_aplicadas"]["R4_conversion_tipos"] = {
            "descripcion": "Validar y convertir tipos de datos",
            "registros_eliminados_fecha_invalida": errores_fecha,
            "registros_eliminados_monto_invalido": errores_monto,
        }

    # ── Regla 5: Filtrar valores fuera de rango ───────────────────────────────
    # ⚠️  CRITERIO PARCIALMENTE INCUMPLIDO: solo filtra negativos.
    # MAX_MONTO está importado pero no se usa en el filtro de esta regla.
    def filtrar_rangos(self) -> None:
        """Filtra registros con valores numéricos fuera de rango permitido."""
        antes = len(self.df)
        if "monto" in self.df.columns:
            # Solo elimina negativos; valores > MAX_MONTO NO se eliminan
            self.df = self.df[self.df["monto"] >= MIN_MONTO]
        afectados = antes - len(self.df)
        self.report["reglas_aplicadas"]["R5_rangos_validos"] = {
            "descripcion": (
                "Filtrar valores fuera de rango "
                "(solo mínimo aplicado; máximo no validado — deuda técnica)"
            ),
            "min_monto": MIN_MONTO,
            "max_monto_configurado": MAX_MONTO,
            "max_monto_aplicado": False,   # Incumplimiento documentado
            "registros_eliminados": afectados,
        }

    # ── Pipeline principal ────────────────────────────────────────────────────
    def run(self) -> pd.DataFrame:
        """Ejecuta el pipeline de limpieza y retorna el DataFrame limpio."""
        self.eliminar_nulos_obligatorios()
        self.normalizar_textos()
        # R3 (duplicados) — NO invocada intencionadamente
        self.convertir_tipos()
        self.filtrar_rangos()

        self.report["total_registros_finales"] = len(self.df)
        self.report["registros_eliminados_total"] = (
            self.report["total_registros_iniciales"]
            - self.report["total_registros_finales"]
        )
        return self.df

    # ── Exportar resultados ───────────────────────────────────────────────────
    def guardar_dataset(self, ruta: str) -> None:
        self.df.to_csv(ruta, index=False)

    def guardar_reporte(self, ruta: str) -> None:
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(self.report, f, indent=2, ensure_ascii=False, default=str)

    def get_report(self) -> dict:
        return self.report
