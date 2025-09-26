import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

# --- Page Configuration ---
st.set_page_config(
    page_title="Dashboard de Ventas - Madame Sucrée",
    page_icon="🍰",
    layout="wide"
)

# --- Data Loading and Caching ---
@st.cache_data
def load_data(filepath="Ventas23_24_25.xlsx"):
    """
    Loads, cleans, and transforms the sales data from a local Excel file.
    This function is cached to improve performance.
    """
    try:
        # UPDATED: Reading the .xlsx file directly as per your working code
        df = pd.read_excel(filepath, engine='openpyxl')
    except FileNotFoundError:
        st.error(f"Error: El archivo '{filepath}' no fue encontrado. Asegúrate de que esté en la misma carpeta que el script.")
        return pd.DataFrame()

    # --- 1. Explicit Column Renaming ---
    # We map the exact original column names to the names we will use in the code.
    rename_map = {
        'Fecha_creacion': 'date',
        'Categoria': 'category',
        'Nombre': 'product_name',
        'Nombre tercero': 'customer_name',
        'Cantidad': 'quantity',
        'Venta_neta': 'net_sale'
    }
    df.rename(columns=rename_map, inplace=True)

    # --- 2. Data Type Conversion ---
    df['date'] = pd.to_datetime(df['date'], dayfirst=True, errors='coerce')
    
    numeric_cols = ['quantity', 'net_sale']
    for col in numeric_cols:
        if col in df.columns:
            # Convert to string first to handle mixed types, then replace comma
            df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', ''), errors='coerce')

    # Drop rows where critical conversions failed
    df.dropna(subset=['date', 'net_sale', 'quantity'], inplace=True)
    
    # --- 3. Feature Engineering ---
    df['year'] = df['date'].dt.year
    df['month'] = df['date'].dt.to_period('M')
    df['week'] = df['date'].dt.to_period('W')
    
    return df

# --- Main App ---
df = load_data()

if not df.empty:
    # --- Sidebar Filters ---
    st.sidebar.image("https://placehold.co/300x100/f8c8dc/4a4a4a?text=Madame+Sucr%C3%A9e&font=raleway", use_column_width=True)
    st.sidebar.title("Filtros del Dashboard")

    timeframe = st.sidebar.radio(
        "Selecciona un Período de Análisis:",
        ('Últimos 7 días', 'Este Mes', 'Últimos 30 días'),
        horizontal=True
    )

    # --- Date Calculation Logic ---
    today = datetime.now()
    if timeframe == 'Últimos 7 días':
        start_date = today - timedelta(days=7)
    elif timeframe == 'Este Mes':
        start_date = today.replace(day=1)
    else: # Últimos 30 días
        start_date = today - timedelta(days=30)
    
    end_date = today
    
    start_date_ly = start_date - timedelta(days=365)
    end_date_ly = end_date - timedelta(days=365)

    df_current = df[(df['date'] >= start_date) & (df['date'] <= end_date)]
    df_last_year = df[(df['date'] >= start_date_ly) & (df['date'] <= end_date_ly)]

    # --- Dashboard Layout (Tabs) ---
    tab1, tab2, tab3 = st.tabs(["**Resumen General 📈**", "**Análisis de 'Cash Cows' 🍰**", "**Clientes Clave 👥**"])
    
    # --- TAB 1: General Summary ---
    with tab1:
        st.header(f"Resumen de Rendimiento: {timeframe}")
        st.markdown(f"Análisis del **{start_date.strftime('%d de %b, %Y')}** al **{end_date.strftime('%d de %b, %Y')}**.")

        sales_current = df_current['net_sale'].sum()
        sales_ly = df_last_year['net_sale'].sum()
        sales_delta = ((sales_current - sales_ly) / sales_ly) * 100 if sales_ly > 0 else 100

        units_current = df_current['quantity'].sum()
        units_ly = df_last_year['quantity'].sum()
        units_delta = ((units_current - units_ly) / units_ly) * 100 if units_ly > 0 else 100
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric(label=f"Ventas Netas ({timeframe})", value=f"${sales_current:,.0f}", delta=f"{sales_delta:.1f}% vs. año anterior")
        with col2:
            st.metric(label=f"Unidades Vendidas ({timeframe})", value=f"{units_current:,.0f}", delta=f"{units_delta:.1f}% vs. año anterior")

        if sales_delta < 0:
            st.warning(f"**Llamado a la Acción:** Estamos un {abs(sales_delta):.1f}% por debajo del año pasado. Es momento de impulsar las ventas de nuestros productos estrella y contactar a clientes clave.")
        else:
            st.success(f"**¡Excelente Rendimiento!** Superamos en un {sales_delta:.1f}% al año pasado. Mantengamos el impulso y exploremos nuevas oportunidades.")
        
        st.subheader("Tendencia Diaria de Ventas Netas")
        daily_sales_current = df_current.groupby(df_current['date'].dt.date)['net_sale'].sum().rename("Periodo Actual")
        daily_sales_ly = df_last_year.groupby(df_last_year['date'].dt.date)['net_sale'].sum()
        daily_sales_ly.index = daily_sales_ly.index + pd.DateOffset(years=1)
        daily_sales_ly = daily_sales_ly.rename("Año Anterior")
        
        trend_df = pd.concat([daily_sales_current, daily_sales_ly], axis=1)
        st.line_chart(trend_df)
    
    # --- TAB 2: Cash Cow Analysis ---
    with tab2:
        st.header("Análisis de 'Cash Cows': TORTAS")
        st.markdown("Nuestra categoría 'Tortas' es el motor de ingresos. Monitorea su rendimiento semanal y ¡vamos por el récord!")
        
        df_tortas = df[df['category'] == 'Tortas']
        
        if not df_tortas.empty:
            weekly_units_tortas = df_tortas.groupby('week')['quantity'].sum()
            record_semanal = weekly_units_tortas.max() if not weekly_units_tortas.empty else 0
            
            # FIXED: Convert 'today' to a Pandas Timestamp before using .to_period()
            current_week_period = pd.Timestamp(today).to_period('W')
            unidades_semana_actual = weekly_units_tortas.get(current_week_period, 0)

            progreso = (unidades_semana_actual / record_semanal) * 100 if record_semanal > 0 else 0

            col1, col2 = st.columns([1, 2])
            with col1:
                st.metric(label="Récord Semanal a Batir (Unidades)", value=f"{record_semanal:,.0f}")
                st.metric(label="Unidades Vendidas esta Semana", value=f"{unidades_semana_actual:,.0f}")
            
            with col2:
                st.write(f"**Progreso para romper el récord esta semana:**")
                st.progress(int(progreso))
                if progreso >= 100:
                    st.balloons()
                    st.success("¡FELICIDADES! ¡Se ha roto un nuevo récord semanal!")
                elif record_semanal > 0 :
                    st.info(f"Faltan **{int(record_semanal - unidades_semana_actual)}** unidades para un nuevo récord.")

            st.subheader(f"Top 10 Tortas más vendidas ({timeframe})")
            top_tortas = df_current[df_current['category'] == 'Tortas'].groupby('product_name')['quantity'].sum().nlargest(10)
            st.bar_chart(top_tortas)
        else:
            st.warning("No se encontraron datos para la categoría 'Tortas' en el archivo.")

    # --- TAB 3: Key Customer Analysis ---
    with tab3:
        st.header("Análisis de Clientes Clave")
        top_20_customers = df['customer_name'].value_counts().nlargest(20).index.tolist()
        
        selected_customers = st.multiselect(
            "Selecciona clientes para analizar:",
            options=top_20_customers,
            default=top_20_customers[:5]
        )
        
        if selected_customers:
            df_cust_current = df_current[df_current['customer_name'].isin(selected_customers)]
            df_cust_ly = df_last_year[df_last_year['customer_name'].isin(selected_customers)]
            
            sales_cust_current = df_cust_current['net_sale'].sum()
            sales_cust_ly = df_cust_ly['net_sale'].sum()
            cust_delta = ((sales_cust_current - sales_cust_ly) / sales_cust_ly) * 100 if sales_ly > 0 else 100
            
            participation = (sales_cust_current / df_current['net_sale'].sum()) * 100 if df_current['net_sale'].sum() > 0 else 0
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric(label=f"Ventas de Clientes Seleccionados ({timeframe})", value=f"${sales_cust_current:,.0f}", delta=f"{cust_delta:.1f}% vs. año anterior")
            with col2:
                st.metric(label="% de Participación en Ventas Totales", value=f"{participation:.1f}%")
            
            st.subheader("Tendencia de Compra Mensual (Últimos 12 Meses)")
            df_last_12m = df[df['date'] >= (today - timedelta(days=365))]
            df_cust_trend = df_last_12m[df_last_12m['customer_name'].isin(selected_customers)]
            monthly_cust_trend = df_cust_trend.groupby('month')['net_sale'].sum()
            st.area_chart(monthly_cust_trend)
        else:
            st.info("Selecciona al menos un cliente para ver el análisis.")

else:
    st.warning("No se pudieron cargar los datos. Por favor, verifica el archivo Excel.")

