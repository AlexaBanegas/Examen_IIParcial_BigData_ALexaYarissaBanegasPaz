import pandas as pd
import os
import re

# Carga de datos
df = pd.read_csv('ventas.csv', encoding='latin-1')

# Limpieza previa de datos para evitar errores
df['Producto'] = df['Producto'].astype(str).str.strip()
cols_num = ['Total', 'PrecioUnitario', 'Cantidad']
for col in cols_num:
    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

lista_resumen_global = []

# Obtener lista única de productos para iterar
productos_unicos = df['Producto'].unique()

for prod in productos_unicos:
    # Filtrar datos del producto actual
    datos_producto = df[df['Producto'] == prod].copy()
    
    # Limpie nombres de carpetas y archivos (sin comillas, signos no válidos ni espacios erróneos).
    # Usamos expresiones regulares para quitar caracteres prohibidos en Windows/Linux
    nombre_limpio = re.sub(r'[<>:"/\\|?*]', '', prod).strip()
    nombre_carpeta = f"salidas/Producto={nombre_limpio}"
    
    # Exporte registros en subcarpetas según producto:
    # salidas/Producto=Laptop/archivo.csv
    os.makedirs(nombre_carpeta, exist_ok=True)
    datos_producto.to_csv(f"{nombre_carpeta}/archivo.csv", index=False)
    
    # Calculos de métricas
    total_ventas = datos_producto['Total'].sum()
    cantidad_reg = len(datos_producto)
    precio_promedio = datos_producto['PrecioUnitario'].mean()
    
    # Genere un resumen.txt en cada carpeta con:
    # Total de ventas del producto
    # Cantidad de registros
    # Precio Unitario promedio
    ruta_txt = f"{nombre_carpeta}/resumen.txt"
    with open(ruta_txt, 'w', encoding='utf-8') as f:
        f.write(f"Producto: {prod}\n")
        f.write(f"Total de ventas: {total_ventas:.2f}\n")
        f.write(f"Cantidad de registros: {cantidad_reg}\n")
        f.write(f"Precio Unitario promedio: {precio_promedio:.2f}\n")
    
    # Agregar a la lista para el resumen global
    lista_resumen_global.append({
        'Producto': prod,
        'Total_Ventas': total_ventas,
        'Cantidad_Registros': cantidad_reg,
        'Precio_Promedio': precio_promedio
    })

# Genere un resumen global (CSV) con métricas por producto.
df_global = pd.DataFrame(lista_resumen_global)
df_global.to_csv("resumen_global_productos.csv", index=False)

print("Proceso de exportacion segmentada completado.")
print(f"Se han generado {len(productos_unicos)} subcarpetas en 'salidas/'.")