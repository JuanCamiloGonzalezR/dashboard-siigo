import streamlit as st
import pandas as pd
from siigo_api import get_invoices

# --- Configuración de la Página ---
st.set_page_config(
    page_title="Dashboard de Ventas Siigo",
    page_icon="📊",
    layout="wide"
)

# --- Función para Cargar y Cachear los Datos ---
@st.cache_data(ttl="1d")
def load_data():
    username = st.secrets["siigo_username"]
    access_key = st.secrets["siigo_access_key"]
    invoice_data = get_invoices(username, access_key)
    
    if invoice_data and 'results' in invoice_data:
        df = pd.DataFrame(invoice_data['results'])
        df['date'] = pd.to_datetime(df['date'])
        df['total'] = pd.to_numeric(df['total'])
        # --- NUEVO: Extraer la identificación del cliente ---
        # La columna 'customer' es un diccionario, extraemos el ID para poder filtrar.
        df['customer_id'] = df['customer'].apply(lambda x: x.get('identification'))
        return df
    else:
        return pd.DataFrame()

# --- Cuerpo Principal del Dashboard ---
st.title("📊 Dashboard de Ventas - Madame Sucrée")

df_invoices = load_data()

if not df_invoices.empty:

    # --- INICIO DE LA NUEVA SECCIÓN: FILTRO POR CLIENTE ---

    st.sidebar.header("Filtros") # Añadimos un encabezado a la barra lateral
    
    # 1. Crear la lista de clientes para el filtro
    # Usamos .unique() para no tener clientes repetidos.
    customer_list = ["Todos"] + df_invoices['customer_id'].unique().tolist()
    
    # 2. Crear el widget de selección en la barra lateral
    selected_customer = st.sidebar.selectbox("Selecciona un Cliente:", options=customer_list)

    # 3. Filtrar el DataFrame según la selección
    if selected_customer == "Todos":
        df_filtered = df_invoices
    else:
        df_filtered = df_invoices[df_invoices['customer_id'] == selected_customer]

    # --- FIN DE LA NUEVA SECCIÓN ---


    # --- AHORA TODOS LOS CÁLCULOS USAN el DataFrame FILTRADO (`df_filtered`) ---

    st.success(f"Mostrando datos para: **{selected_customer}**")

    # --- Sección de KPIs ---
    st.markdown("## Métricas Principales")
    total_invoices = len(df_filtered)
    total_revenue = df_filtered['total'].sum()
    # Evitar división por cero si no hay facturas
    average_sale = total_revenue / total_invoices if total_invoices > 0 else 0

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total de Facturas", value=total_invoices)
    with col2:
        st.metric(label="Monto Total Facturado", value=f"${total_revenue:,.2f}")
    with col3:
        st.metric(label="Valor Promedio por Factura", value=f"${average_sale:,.2f}")

    st.markdown("---")

    # --- Gráfico de Ventas Mensuales ---
    st.markdown("## Ventas Mensuales")
    df_filtered['month'] = df_filtered['date'].dt.to_period('M').astype(str)
    monthly_sales = df_filtered.groupby('month')['total'].sum()
    
    st.bar_chart(monthly_sales)

    # --- Tabla de Datos Crudos ---
    st.subheader("Detalle de Facturas")
    st.dataframe(df_filtered)
else:
    st.error("No se pudieron cargar los datos desde Siigo.")