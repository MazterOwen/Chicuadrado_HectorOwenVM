import pandas as pd #biblioteca para manejar datos de forma tabular
from scipy.stats import chi2_contingency
import numpy as np

# --- CONFIGURACIÓN Y LECTURA DE DATOS ---

#ruta del documento
archivo = "C:\\Users\\owenh\\PycharmProjects\\Chi cuadrado\\datos.xlsx"

try:
    # Leer el archivo Excel
    df = pd.read_excel(archivo)
    print("\n✅ Documento leído con éxito")
except FileNotFoundError:
    print(f"ERROR: No se encontró el archivo en la ruta: {archivo}")
    exit()

# Definición de los nombres de las columnas
COLUMNA_FILA = df.columns[0] #  primera columna es 'Grupo de edad'
COLUMNA_COLUMNA = df.columns[1] # segunda columna es 'Género favorito'

# --- 1. TABLA DE FRECUENCIAS OBSERVADAS (O) ---

# Reordenar categorías de filas (opcional, para estética)
try:
    df[COLUMNA_FILA] = pd.Categorical(
        df[COLUMNA_FILA],
        # Ajusta estas categorías si son diferentes en tu archivo
        categories=['Jóvenes', 'Adultos', 'Adultos mayores'],
        ordered=True
    )
except ValueError:
    pass # Si falla, usa el orden por defecto

# Crear la tabla de Contingencia COMPLETA con totales
tabla_observada_completa = pd.crosstab( #crossbat permite crear la tablita
    index=df[COLUMNA_FILA], #Define qué variable del DataFrame (df) será usada como filas de la tabla.
    columns=df[COLUMNA_COLUMNA], #Definimos qué variable usaremos como columnas de la tabla.
    margins=True, #indico a pandas que agregue los totales de filas y columnas.
    margins_name='TOTAL' #nombre de fila de los totales
)

# Quitar el nombre del índice y columnas para una mejor presentación
tabla_observada_completa.index.name = None
tabla_observada_completa.columns.name = None

print("\n" + "="*70)
print("TABLA 1: FRECUENCIAS OBSERVADAS (O) CON TOTALES")
print("="*70)
print(tabla_observada_completa)

# --- 2. CÁLCULO Y TABLA DE FRECUENCIAS ESPERADAS (E) ---

# Para el cálculo de Chi-Cuadrado, se necesita la tabla de datos SIN los totales.
# .iloc[:-1, :-1] selecciona todo menos la última fila y la última columna ('TOTAL').
tabla_observada_solo_datos = tabla_observada_completa.iloc[:-1, :-1] #lee la tabla completa pero solo extrae los datos sin los totales

# Llama a la función chi2_contingency() del módulo scipy.stats, la cual aplica la prueba estadística de independencia de Chi-cuadrado (χ²)
chi2, p_valor, grados_libertad, frecuencias_esperadas_array = chi2_contingency(tabla_observada_solo_datos)

# Crear el DataFrame de las Frecuencias Esperadas (E)
frecuencias_esperadas_df_solo_datos = pd.DataFrame(
    frecuencias_esperadas_array,
    index=tabla_observada_solo_datos.index,
    columns=tabla_observada_solo_datos.columns
).round(2) #Redondea todos los valores numéricos a 2 decimales


# Se usa np.sum() para sumar y luego se insertan las filas/columnas
frecuencias_esperadas_df_completa = frecuencias_esperadas_df_solo_datos.copy()
frecuencias_esperadas_df_completa['TOTAL'] = np.sum(frecuencias_esperadas_df_solo_datos, axis=1).round(2)
frecuencias_esperadas_df_completa.loc['TOTAL'] = np.sum(frecuencias_esperadas_df_completa, axis=0).round(2)

print("\n" + "="*70)
print("TABLA 2: FRECUENCIAS ESPERADAS (E) CON TOTALES")
print("="*70)
print(frecuencias_esperadas_df_completa)


# --- 3. TABLA DE CONTRIBUYENTES DE CHI-CUADRADO: (O-E)²/E ---

# Usar las tablas SIN totales para el cálculo
O = tabla_observada_solo_datos
E = frecuencias_esperadas_df_solo_datos

# Calcular el contribuyente de Chi-Cuadrado para cada celda
# La fórmula es (O - E)² / E
tabla_contribuyentes = ((O - E)**2 / E).round(4)

# Agregar la suma total de contribuyentes para verificar que es igual al estadístico Chi-Cuadrado
suma_contribuyentes = tabla_contribuyentes.sum().sum().round(4)

print("\n" + "="*70)
print("TABLA 3: CONTRIBUYENTES DE CHI-CUADRADO ( (Oᵢ - Eᵢ)² / Eᵢ )")
print("="*70)
print(tabla_contribuyentes)

# --- 4. RESULTADOS FINALES Y CONCLUSIÓN ---

print("\n" + "="*70)
print("RESUMEN DEL TEST Y CONCLUSIÓN")
print("="*70)
print(f"Estadístico Chi-Cuadrado (χ²): {chi2:.4f} (Coincide con la Suma Total de la Tabla 3: {suma_contribuyentes})")
print(f"P-valor: {p_valor:.4f}")
print(f"Grados de Libertad (df): {grados_libertad}")

# Conclusión de la Hipótesis
alfa = 0.05
print("\nInterpretación (con Nivel de Significancia α = 0.05):")

if p_valor < alfa:
    print("➡️ **RECHAZAMOS la Hipótesis Nula (H₀).**")
    print("El p-valor es menor que 0.05. Hay evidencia de que **existe una relación significativa** entre el grupo de edad y el género favorito.")
else:
    print("➡️ **NO RECHAZAMOS la Hipótesis Nula (H₀).**")
    print("El p-valor es mayor o igual a 0.05. No hay suficiente evidencia para afirmar que el grupo de edad y el género favorito estén relacionados.")