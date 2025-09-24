import streamlit as st
import pandas as pd
from datetime import datetime

# --- Configuración de la Página ---
st.set_page_config(page_title="Dashboard de Ventas", page_icon="📈", layout="wide")

# --- Cuerpo Principal del Dashboard ---
st.title("📈 Dashboard de Análisis de Ventas - Madame Sucrée")
st.write("Sube el reporte de ventas de Siigo para visualizar los análisis.")

# --- Barra Lateral ---
st.sidebar.header("Carga de Datos")
uploaded_file = st.sidebar.file_uploader(
    "Sube tu reporte (Excel o CSV)",
    type=['xlsx', 'csv']
)

# --- La aplicación solo se ejecuta si se sube un archivo ---
if uploaded_file is not None:
    try:
        # --- Carga y Limpieza de Datos ---
        if uploaded_file.name.endswith('.xlsx'):
            df_raw = pd.read_excel(uploaded_file)
        else:
            df_raw = pd.read_csv(uploaded_file)
        
        st.sidebar.success("¡Archivo cargado y procesado!")
        
        # --- Normalización de Datos (MAPEADO CON LAS NUEVAS COLUMNAS) ---
        column_mapping = {
            'Fecha': 'date',
            'Cliente': 'customer_name',
            'Nombre producto': 'product_name',
            'Grupo inventario': 'inventory_group',
            'Cantidad vendida': 'quantity_sold',
            'Total': 'total'
        }
        df = df_raw.rename(columns=column_mapping)
        
        # Limpieza de datos
        # Convertimos columnas a los tipos correctos, manejando errores
        df['date'] = pd.to_datetime(df['date'], format='%Y', errors='coerce')
        df['total'] = pd.to_numeric(df['total'].astype(str).str.replace(',', ''), errors='coerce')
        df['quantity_sold'] = pd.to_numeric(df['quantity_sold'], errors='coerce')
        
        # Eliminamos filas donde la limpieza haya fallado en columnas críticas
        df.dropna(subset=['date', 'total', 'quantity_sold'], inplace=True)

        if df.empty:
            st.error("Alerta: Después de la limpieza, no quedaron datos válidos. Revisa el archivo original.")
        else:
            # --- Filtros de Fecha para Análisis YoY ---
            st.sidebar.markdown("---")
            st.sidebar.header("Análisis de Período")

            today = datetime.now().date()
            start_of_year = today.replace(month=1, day=1)

            start_date = st.sidebar.date_input('Fecha de Inicio', value=start_of_year)
            end_date = st.sidebar.date_input('Fecha de Fin', value=today)
            
            # --- Lógica de Cálculo YoY ---
            df_current_period = df[(df['date'].dt.date >= start_date) & (df['date'].dt.date <= end_date)]

            start_date_previous = start_date.replace(year=start_date.year - 1)
            end_date_previous = end_date.replace(year=end_date.year - 1)

            df_previous_period = df[(df['date'].dt.date >= start_date_previous) & (df['date'].dt.date <= end_date_previous)]

            total_revenue_current = df_current_period['total'].sum()
            total_revenue_previous = df_previous_period['total'].sum()

            yoy_growth = 0
            if total_revenue_previous > 0:
                yoy_growth = ((total_revenue_current - total_revenue_previous) / total_revenue_previous) * 100
            
            # --- Visualización del Dashboard ---
            st.markdown("### Métricas de Crecimiento (Año vs. Año)")
            st.info(f"Comparando {start_date.strftime('%d/%m/%Y')} - {end_date.strftime('%d/%m/%Y')} contra el año anterior.")

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric(
                    label="Ingresos del Período Actual",
                    value=f"${total_revenue_current:,.0f}",
                    delta=f"{yoy_growth:.1f}%"
                )
            with col2:
                st.metric(label="Ingresos del Período Anterior", value=f"${total_revenue_previous:,.0f}")
            with col3:
                st.metric(label="Total Unidades Vendidas (Actual)", value=f"{df_current_period['quantity_sold'].sum():,.0f}")
            
            st.markdown("---")
            
            # --- NUEVOS GRÁFICOS PARA TOMA DE DECISIONES ---
            st.markdown("### Análisis de Producto y Categoría (Período Actual)")

            col_charts1, col_charts2 = st.columns(2)
            with col_charts1:
                st.markdown("#### Ventas por Grupo de Inventario")
                sales_by_group = df_current_period.groupby('inventory_group')['total'].sum().sort_values(ascending=False)
                st.bar_chart(sales_by_group, use_container_width=True)

            with col_charts2:
                st.markdown("#### Top 10 Productos más Vendidos (por Ingresos)")
                top_products_revenue = df_current_period.groupby('product_name')['total'].sum().nlargest(10)
                st.bar_chart(top_products_revenue, use_container_width=True)

            # Tabla de detalle
            st.markdown("---")
            st.subheader("Detalle de Ventas (Período Actual)")
            
            # Mostramos las columnas más relevantes
            display_columns = [
                'date', 'customer_name', 'product_name', 
                'inventory_group', 'quantity_sold', 'total'
            ]
            st.dataframe(df_current_period[display_columns])

    except Exception as e:
        st.error(f"Ocurrió un error al procesar el archivo: {e}")
