"""
test_cleaner.py
---------------
Pruebas unitarias para cada regla de limpieza.

NOTA: Las pruebas de R3 (duplicados) y R5 máximo están marcadas con
xfail/documentadas para reflejar los criterios intencionalmente incumplidos.
"""

import pytest
import pandas as pd
from io import StringIO
from src.cleaner import DataCleaner, MAX_MONTO


# ── Fixture base ──────────────────────────────────────────────────────────────
@pytest.fixture
def df_base():
    csv = """id,nombre,fecha,monto,categoria,email
1,Juan Pérez,2024-01-15,1500.00,ventas,juan@email.com
2,  María López  ,2024-02-20,2300.50,MARKETING,maria@email.com
3,Carlos Ruiz,2024-03-10,-500.00,ventas,carlos@email.com
4,Ana Torres,2024-04-05,800.00,finanzas,ana@email.com
5,Pedro Gómez,fecha_invalida,1200.00,ventas,pedro@email.com
6,Lucía Vargas,2024-05-12,3400.00,FINANZAS,lucia@email.com
7,,2024-06-01,900.00,ventas,
2,  María López  ,2024-02-20,2300.50,MARKETING,maria@email.com
8,Roberto Silva,2024-07-19,150.75,marketing,roberto@email.com
9,Carmen Díaz,2024-08-30,99999999.00,ventas,carmen@email.com
10,Sofía Reyes,,600.00,finanzas,sofia@email.com
1,Juan Pérez,2024-01-15,1500.00,ventas,juan@email.com
"""
    return pd.read_csv(StringIO(csv))


@pytest.fixture
def df_vacio():
    return pd.DataFrame(columns=["id", "nombre", "fecha", "monto", "categoria", "email"])


# ── R1: Nulos en campos obligatorios ──────────────────────────────────────────
class TestR1NulosObligatorios:
    def test_elimina_fila_sin_id(self, df_base):
        cleaner = DataCleaner(df_base)
        cleaner.eliminar_nulos_obligatorios()
        assert cleaner.df["id"].isna().sum() == 0
        assert (cleaner.df["id"].astype(str).str.strip() == "").sum() == 0

    def test_elimina_fila_sin_fecha(self, df_base):
        cleaner = DataCleaner(df_base)
        cleaner.eliminar_nulos_obligatorios()
        assert cleaner.df["fecha"].isna().sum() == 0

    def test_reporte_registra_eliminados(self, df_base):
        cleaner = DataCleaner(df_base)
        cleaner.eliminar_nulos_obligatorios()
        r = cleaner.report["reglas_aplicadas"]["R1_nulos_obligatorios"]
        assert r["registros_eliminados"] >= 1

    def test_maneja_dataframe_vacio(self, df_vacio):
        cleaner = DataCleaner(df_vacio)
        cleaner.eliminar_nulos_obligatorios()
        assert len(cleaner.df) == 0


# ── R2: Normalización de textos ───────────────────────────────────────────────
class TestR2NormalizacionTextos:
    def test_sin_espacios_al_inicio_fin(self, df_base):
        cleaner = DataCleaner(df_base)
        cleaner.normalizar_textos()
        texto_cols = cleaner.df.select_dtypes(include=["object"]).columns
        for col in texto_cols:
            assert not cleaner.df[col].dropna().str.startswith(" ").any(), \
                f"Columna '{col}' tiene espacios al inicio"
            assert not cleaner.df[col].dropna().str.endswith(" ").any(), \
                f"Columna '{col}' tiene espacios al final"

    def test_todo_en_minusculas(self, df_base):
        cleaner = DataCleaner(df_base)
        cleaner.normalizar_textos()
        texto_cols = ["nombre", "categoria", "email"]
        for col in texto_cols:
            valores = cleaner.df[col].dropna()
            assert (valores == valores.str.lower()).all(), \
                f"Columna '{col}' contiene mayúsculas"

    def test_reporte_incluye_columnas(self, df_base):
        cleaner = DataCleaner(df_base)
        cleaner.normalizar_textos()
        r = cleaner.report["reglas_aplicadas"]["R2_normalizacion_textos"]
        assert "columnas_afectadas" in r
        assert len(r["columnas_afectadas"]) > 0

    def test_maneja_dataframe_vacio(self, df_vacio):
        cleaner = DataCleaner(df_vacio)
        cleaner.normalizar_textos()
        assert len(cleaner.df) == 0


# ── R3: Duplicados — CRITERIO INCUMPLIDO ─────────────────────────────────────
class TestR3Duplicados:
    @pytest.mark.xfail(
        reason="R3 (eliminar_duplicados) no se invoca en el pipeline — criterio incumplido intencionadamente"
    )
    def test_pipeline_completo_sin_duplicados(self, df_base):
        """El pipeline completo DEBERÍA no tener duplicados, pero los tiene."""
        cleaner = DataCleaner(df_base)
        cleaner.run()
        assert not cleaner.df.duplicated(subset=["id"]).any(), \
            "El dataset final CONTIENE duplicados (criterio incumplido)"

    def test_metodo_duplicados_funciona_si_se_invoca(self, df_base):
        """La función sí existe y funciona si se llama directamente."""
        cleaner = DataCleaner(df_base)
        cleaner.eliminar_nulos_obligatorios()
        cleaner.eliminar_duplicados()
        assert not cleaner.df.duplicated(subset=["id"]).any()

    def test_pipeline_conserva_duplicados(self, df_base):
        """Verifica el comportamiento actual (incumplimiento documentado)."""
        cleaner = DataCleaner(df_base)
        cleaner.run()
        # Se espera que SÍ haya duplicados (criterio NO cumplido)
        tiene_duplicados = cleaner.df.duplicated(subset=["id"]).any()
        assert tiene_duplicados, \
            "Inesperado: el pipeline eliminó los duplicados (el incumplimiento ya fue corregido)"

    def test_maneja_dataframe_sin_duplicados(self, df_base):
        df_unico = df_base.drop_duplicates()
        cleaner = DataCleaner(df_unico)
        cleaner.eliminar_duplicados()
        assert len(cleaner.df) == len(df_unico)


# ── R4: Conversión de tipos ───────────────────────────────────────────────────
class TestR4ConversionTipos:
    def test_fechas_son_datetime(self, df_base):
        cleaner = DataCleaner(df_base)
        cleaner.eliminar_nulos_obligatorios()
        cleaner.convertir_tipos()
        assert pd.api.types.is_datetime64_any_dtype(cleaner.df["fecha"])

    def test_montos_son_numericos(self, df_base):
        cleaner = DataCleaner(df_base)
        cleaner.eliminar_nulos_obligatorios()
        cleaner.convertir_tipos()
        assert pd.api.types.is_float_dtype(cleaner.df["monto"])

    def test_fecha_invalida_eliminada(self, df_base):
        cleaner = DataCleaner(df_base)
        cleaner.eliminar_nulos_obligatorios()
        cleaner.convertir_tipos()
        assert cleaner.df["fecha"].isna().sum() == 0

    def test_reporte_registra_errores(self, df_base):
        cleaner = DataCleaner(df_base)
        cleaner.eliminar_nulos_obligatorios()
        cleaner.convertir_tipos()
        r = cleaner.report["reglas_aplicadas"]["R4_conversion_tipos"]
        assert r["registros_eliminados_fecha_invalida"] >= 1

    def test_maneja_dataframe_vacio(self, df_vacio):
        cleaner = DataCleaner(df_vacio)
        cleaner.convertir_tipos()
        assert len(cleaner.df) == 0


# ── R5: Rangos válidos — CRITERIO PARCIALMENTE INCUMPLIDO ────────────────────
class TestR5RangosValidos:
    def test_no_hay_valores_negativos(self, df_base):
        cleaner = DataCleaner(df_base)
        cleaner.run()
        assert (cleaner.df["monto"] >= 0).all()

    @pytest.mark.xfail(
        reason="Filtro de máximo (MAX_MONTO=1_000_000) no implementado — criterio parcialmente incumplido"
    )
    def test_no_hay_valores_sobre_maximo(self, df_base):
        """Esperado: ningún monto supera MAX_MONTO. Actualmente falla."""
        cleaner = DataCleaner(df_base)
        cleaner.run()
        assert (cleaner.df["monto"] <= MAX_MONTO).all(), \
            f"Hay montos superiores a {MAX_MONTO} (filtro máximo no aplicado)"

    def test_reporte_documenta_incumplimiento(self, df_base):
        """El reporte debe indicar que max_monto_aplicado es False."""
        cleaner = DataCleaner(df_base)
        cleaner.run()
        r = cleaner.report["reglas_aplicadas"]["R5_rangos_validos"]
        assert r["max_monto_aplicado"] is False

    def test_maneja_dataframe_vacio(self, df_vacio):
        cleaner = DataCleaner(df_vacio)
        cleaner.run()
        assert len(cleaner.df) == 0


# ── Integración: pipeline completo ───────────────────────────────────────────
class TestPipelineIntegracion:
    def test_pipeline_retorna_dataframe(self, df_base):
        cleaner = DataCleaner(df_base)
        result = cleaner.run()
        assert isinstance(result, pd.DataFrame)

    def test_reporte_tiene_estructura_completa(self, df_base):
        cleaner = DataCleaner(df_base)
        cleaner.run()
        r = cleaner.get_report()
        assert "total_registros_iniciales" in r
        assert "total_registros_finales" in r
        assert "registros_eliminados_total" in r
        assert "reglas_aplicadas" in r

    def test_menos_registros_que_entrada(self, df_base):
        cleaner = DataCleaner(df_base)
        df_resultado = cleaner.run()
        assert len(df_resultado) < len(df_base)

    def test_pipeline_maneja_dataframe_vacio(self, df_vacio):
        cleaner = DataCleaner(df_vacio)
        resultado = cleaner.run()
        assert len(resultado) == 0
        assert isinstance(resultado, pd.DataFrame)
```