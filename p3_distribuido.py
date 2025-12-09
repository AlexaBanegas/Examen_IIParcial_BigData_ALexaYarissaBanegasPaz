import pandas as pd

total_final_global = 0
ventas_por_producto = {}
mayor_chunk_indice = 0
mayor_chunk_valor = 0

# Procese ventas.csv en chunks de 1000 filas.
for i, chunk in enumerate(pd.read_csv("ventas.csv", chunksize=1000, encoding='latin-1')):
    
    # (Limpieza preventiva para asegurar que el código funcione)
    chunk['Producto'] = chunk['Producto'].astype(str).str.strip()
    for col in ['Cantidad', 'PrecioUnitario', 'Total']:
        chunk[col] = pd.to_numeric(chunk[col], errors='coerce').fillna(0)

    # En cada chunk calcule Subtotal y un Impuesto según Total:
    # 10% si Total < 5000
    # 15% si Total entre 5000–20000
    # 18% si Total > 20000
    chunk['Subtotal'] = chunk['Cantidad'] * chunk['PrecioUnitario']
    
    def calcular_tasa(total):
        if total < 5000: return total * 0.10
        elif total <= 20000: return total * 0.15
        else: return total * 0.18
        
    chunk['Impuesto'] = chunk['Total'].apply(calcular_tasa)

    # Acumule el Total_Final global.
    suma_chunk = chunk['Total'].sum()
    total_final_global += suma_chunk
    
    if suma_chunk > mayor_chunk_valor:
        mayor_chunk_valor = suma_chunk
        mayor_chunk_indice = i

    # Use un diccionario para acumular ventas por producto.
    agrupado = chunk.groupby('Producto')['Total'].sum()
    for prod, monto in agrupado.items():
        if prod in ventas_por_producto:
            ventas_por_producto[prod] += monto
        else:
            ventas_por_producto[prod] = monto

# Al finalizar, muestre: Total Final Global
# Top 5 productos más vendidos
# El chunk con mayor contribución en ventas
print(f"Total Final Global: {total_final_global:,.2f}")

print("\nTop 5 productos más vendidos:")
lista_ordenada = sorted(ventas_por_producto.items(), key=lambda x: x[1], reverse=True)
for prod, venta in lista_ordenada[:5]:
    print(f"{prod}: {venta:,.2f}")

print(f"\nEl chunk con mayor contribución en ventas: Chunk {mayor_chunk_indice} con {mayor_chunk_valor:,.2f}")