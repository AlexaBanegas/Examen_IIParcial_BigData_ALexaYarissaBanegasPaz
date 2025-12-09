import pandas as pd
# Cargue ambos archivos CSV
ventas = pd.read_csv('ventas.csv', encoding='latin-1')
clientes = pd.read_csv('clientes.csv', encoding='latin-1')
# Normalizamos claves para el merge
ventas['Cliente_Key'] = ventas['Cliente'].astype(str).str.strip().str.lower()
clientes['Cliente_Key'] = clientes['Cliente'].astype(str).str.strip().str.lower()

ventas['Total'] = pd.to_numeric(ventas['Total'], errors='coerce').fillna(0)
ventas['PrecioUnitario'] = pd.to_numeric(ventas['PrecioUnitario'], errors='coerce').fillna(0)

df_completo = ventas.merge(clientes, on='Cliente_Key', how='left', suffixes=('', '_y'))

if 'Cliente_y' in df_completo.columns:
    df_completo.drop(columns=['Cliente_y'], inplace=True)


df_completo['Ciudad'] = df_completo['Ciudad'].fillna('Desconocida')
df_completo['Categoria_Cliente'] = df_completo['Categoria_Cliente'].fillna('Sin Categoría')

# Agrupe por Cliente, Producto, Ciudad y Categoria_Cliente
columnas_agrupacion = ['Cliente', 'Producto', 'Ciudad', 'Categoria_Cliente']


cols_validas = [c for c in columnas_agrupacion if c in df_completo.columns]

reporte = df_completo.groupby(cols_validas).agg({
    'Total': 'sum',
    'PrecioUnitario': 'mean',
    'Cliente': 'count' 
}).rename(columns={'Cliente': 'Cantidad_Compras'}).reset_index()

# Ordene por Ciudad (asc) y Total (desc).
reporte = reporte.sort_values(by=['Ciudad', 'Total'], ascending=[True, False])

# Exporte a reporte_multinivel.csv.
reporte.to_csv('reporte_multinivel.csv', index=False)



print("--- RESULTADOS DEL REPORTE ---")

# Indique: La ciudad con mayor volumen total.
# Verificamos si hay datos antes de calcular el máximo
agrupado_ciudad = df_completo.groupby('Ciudad')['Total'].sum()
if not agrupado_ciudad.empty:
    ciudad_top = agrupado_ciudad.idxmax()
    monto_top = agrupado_ciudad.max()
    print(f"La ciudad con mayor volumen total: {ciudad_top} ({monto_top:,.2f})")
else:
    print("No se pudo calcular la ciudad top (sin datos).")

# El cliente con mayor variedad de productos.
agrupado_cliente = df_completo.groupby('Cliente')['Producto'].nunique()
if not agrupado_cliente.empty:
    cliente_top = agrupado_cliente.idxmax()
    variedad_top = agrupado_cliente.max()
    print(f"El cliente con mayor variedad de productos: {cliente_top} ({variedad_top} productos)")
else:
    print("No se pudo calcular el cliente top (sin datos).")

print("\nPrimeras 5 filas del reporte generado:")
print(reporte.head().to_string(index=False))