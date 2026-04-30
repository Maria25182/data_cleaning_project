```python
import os
import pandas as pd
import numpy as np
from typing import List, Dict, Union, Optional
from datetime import datetime
import json

class DataCleaner:
    def __init__(
        self, 
        required_columns: List[str], 
        text_columns: Optional[List[str]] = None,
        column_types: Optional[Dict[str, type]] = None,
        range_limits: Optional[Dict[str, Dict[str, Union[int, float]]]] = None,
        output_path: str = 'output/'
    ):
        """
        Inicializar DataCleaner con parámetros de configuración de limpieza.

        Args:
            required_columns: Columnas obligatorias en el DataFrame
            text_columns: Columnas que contienen texto (opcional)
            column_types: Tipos de datos esperados por columna (opcional)
            range_limits: Límites de rango para columnas numéricas (opcional) 
            output_path: Directorio de salida para archivos procesados
        """
        self.required_columns = required_columns
        self.text_columns = text_columns or []
        self.column_types = column_types or {}
        self.range_limits = range_limits or {}
        self.output_path = output_path

        # Preparar estado interno para métricas y reporte
        self.input_data = None
        self.cleaned_data = None
        self.metrics = {
            'initial_rows': 0,
            'final_rows': 0,
            'duplicates_removed': 0,
            'validation_errors': [],
            'null_removals': {},
            'text_normalization': [],
            'type_conversions': [],
            'range_filtering': {},
            'execution_metadata': {
                'start_time': None,
                'end_time': None,
                'duration_seconds': None
            }
        }

        # Crear directorio de salida si no existe
        os.makedirs(output_path, exist_ok=True)

    def cargar_datos(self, source: Union[str, pd.DataFrame]) -> None:
        """
        Cargar datos desde archivo CSV o DataFrame existente.

        Args:
            source: Ruta del archivo CSV o DataFrame
        """
        if isinstance(source, str):
            # Validar existencia de archivo
            if not os.path.exists(source):
                raise FileNotFoundError(f"Archivo no encontrado: {source}")
            
            self.input_data = pd.read_csv(source)
        elif isinstance(source, pd.DataFrame):
            self.input_data = source.copy()
        else:
            raise TypeError("Source debe ser str (path CSV) o DataFrame")

        # Registrar número inicial de filas
        self.metrics['initial_rows'] = len(self.input_data)

    def r1_eliminar_nulos(self) -> None:
        """
        R1: Eliminar filas con nulos en campos obligatorios.
        """
        initial_rows = len(self.cleaned_data)
        self.cleaned_data = self.cleaned_data.dropna(subset=self.required_columns)
        
        # Registrar métricas de eliminación de nulos
        self.metrics['null_removals'] = {
            'total_rows_removed': initial_rows - len(self.cleaned_data),
            'null_columns': self.required_columns
        }

    def r2_normalizar_texto(self) -> None:
        """
        R2: Normalizar texto en columnas configuradas (trim + lowercase).
        """
        if not self.text_columns:
            return

        for col in self.text_columns:
            if col in self.cleaned_data.columns:
                self.cleaned_data[col] = self.cleaned_data[col].astype(str).str.strip().str.lower()
        
        self.metrics['text_normalization'] = self.text_columns

    def r3_eliminar_duplicados(self, subset: Optional[List[str]] = None) -> None:
        """
        R3: Eliminar duplicados con criterio específico.

        Args:
            subset: Lista de columnas para identificar duplicados (opcional)
        """
        initial_rows = len(self.cleaned_data)
        
        # Usar subset si se proporciona, sino usar todas las columnas
        duplicates = self.cleaned_data.duplicated(subset=subset, keep='first')
        self.cleaned_data = self.cleaned_data[~duplicates].reset_index(drop=True)
        
        self.metrics['duplicates_removed'] = initial_rows - len(self.cleaned_data)

    def r4_convertir_tipos(self) -> None:
        """
        R4: Validar y convertir tipos de datos.
        """
        conversions = []
        for col, dtype in self.column_types.items():
            try:
                # Manejar conversiones específicas
                if dtype == 'datetime':
                    self.cleaned_data[col] = pd.to_datetime(self.cleaned_data[col], errors='coerce')
                else:
                    self.cleaned_data[col] = self.cleaned_data[col].astype(dtype)
                conversions.append(col)
            except (TypeError, ValueError) as e:
                self.metrics['validation_errors'].append(f"Error de conversión en {col}: {str(e)}")
        
        # Eliminar filas con conversiones inválidas
        self.cleaned_data = self.cleaned_data.dropna(subset=conversions)
        
        self.metrics['type_conversions'] = conversions

    def r5_filtrar_rangos(self) -> None:
        """
        R5: Filtrar valores numéricos por rangos.
        """
        range_filtering = {}
        for col, limits in self.range_limits.items():
            min_val = limits.get('min', float('-inf'))
            max_val = limits.get('max', float('inf'))
            
            initial_rows = len(self.cleaned_data)
            self.cleaned_data = self.cleaned_data[
                (self.cleaned_data[col] >= min_val) & 
                (self.cleaned_data[col] <= max_val)
            ]
            
            range_filtering[col] = initial_rows - len(self.cleaned_data)
        
        self.metrics['range_filtering'] = range_filtering

    def to_csv(self, filename: Optional[str] = None) -> str:
        """
        Guardar dataset limpio en archivo CSV.

        Args:
            filename: Nombre del archivo de salida (opcional)
        
        Returns:
            Ruta completa del archivo guardado
        """
        if self.cleaned_data is None:
            raise ValueError("No hay datos limpios para guardar. Ejecute primero run().")

        if not filename:
            filename = f'cleaned_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        
        filepath = os.path.join(self.output_path, filename)
        self.cleaned_data.to_csv(filepath, index=False, encoding='utf-8')
        
        return filepath

    def run(self, persist: bool = True) -> Union[pd.DataFrame, Dict]:
        """
        Ejecutar proceso completo de limpieza de datos.

        Args:
            persist: Guardar dataset limpio y reporte automáticamente (default: True)

        Returns:
            DataFrame limpio o diccionario con datos y reporte
        """
        # Iniciar tiempo de ejecución
        self.metrics['execution_metadata']['start_time'] = datetime.now().isoformat()

        try:
            # Clonar datos de entrada para preservar estado original
            self.cleaned_data = self.input_data.copy()

            # Ejecutar reglas de limpieza en orden
            self.r1_eliminar_nulos()
            self.r2_normalizar_texto()
            self.r4_convertir_tipos()
            self.r5_filtrar_rangos()
            self.r3_eliminar_duplicados()

            # Actualizar métricas finales
            self.metrics['final_rows'] = len(self.cleaned_data)

        except Exception as e:
            self.metrics['validation_errors'].append(f"Error durante limpieza: {str(e)}")
            raise
        finally:
            # Finalizar tiempo de ejecución
            end_time = datetime.now()
            self.metrics['execution_metadata']['end_time'] = end_time.isoformat()
            self.metrics['execution_metadata']['duration_seconds'] = (
                end_time - datetime.fromisoformat(self.metrics['execution_metadata']['start_time'])
            ).total_seconds()

        # Generar reporte consolidado
        report = {
            'metrics': self.metrics,
            'cleaned_data': self.cleaned_data.to_dict(orient='records')
        }

        # Guardar reporte JSON (opcional)
        if persist:
            report_path = os.path.join(self.output_path, f'cleaning_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
            with open(report_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, default=str)
            
            # Guardar CSV automáticamente 
            self.to_csv()

        return self.cleaned_data if not persist else report
```