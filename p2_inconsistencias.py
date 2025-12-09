import pandas as pd

# 1. Carga y Limpieza de Datos
# Cambiamos el nombre de la variable principal a 'ventas' para mayor claridad
ventas = pd.read_csv("ventas.csv")

# Lista de columnas que requieren limpieza numérica
vars_numericas = ['Cantidad', 'PrecioUnitario', 'Total']

for var in vars_numericas:
    # Coerción a numérico
    ventas[var] = pd.to_numeric(ventas[var], errors='coerce')
    # Imputación de nulos (Usamos asignación directa en vez de inplace=True)
    media_val = ventas[var].mean()
    ventas[var] = ventas[var].fillna(media_val)

# 2. Lógica de Negocio y Detección de Anomalías

# Requisito: Calcular Subtotal
ventas['Subtotal_Teorico'] = ventas['Cantidad'] * ventas['PrecioUnitario']

# Requisito: Generar Error Relativo
# Optimizacion: Pandas maneja la división por cero devolviendo 'inf', 
# lo cual funciona perfecto para el filtro > 0.05 sin usar np.where
diferencia = abs(ventas['Total'] - ventas['Subtotal_Teorico'])
ventas['Error_Relativo'] = diferencia / abs(ventas['Subtotal_Teorico'])

# Requisito: Detectar inconsistencias > 5%
UMBRAL = 0.05
# Creamos el DataFrame de errores filtrando directamente
registros_erroneos = ventas[ventas['Error_Relativo'] > UMBRAL].copy()

# 3. Reporte y Exportación

# Exportar CSV
# Seleccionamos columnas ordenadas para el reporte
cols_exportar = ['Fecha', 'Cliente', 'Producto', 'Cantidad', 'PrecioUnitario', 
                 'Total', 'Subtotal_Teorico', 'Error_Relativo']

registros_erroneos[cols_exportar].to_csv("inconsistencias.csv", index=False)

# Cálculo de Métricas solicitadas
cant_errores = registros_erroneos.shape[0] # .shape[0] es alternativo a len()

# Promedio del error
avg_error = registros_erroneos['Error_Relativo'].mean()

# Producto más problemático
# Usamos .value_counts().idxmax() que es una forma muy "Pandas" de sacar la moda
prod_frecuente = "Ninguno"
if cant_errores > 0:
    prod_frecuente = registros_erroneos['Producto'].value_counts().idxmax()

# Salida en consola
print(f"--- REPORTE DE CALIDAD DE DATOS ---")
print(f"Total registros con inconsistencias: {cant_errores}")
print(f"Error relativo promedio detectado:   {avg_error:.4f}")
print(f"Producto con mayor tasa de error:    {prod_frecuente}")

if cant_errores > 0:
    print("\nVista previa de inconsistencias:")
    print(registros_erroneos[cols_exportar].head().to_string(index=False))