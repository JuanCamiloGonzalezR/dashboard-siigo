import requests
import toml
import os
from datetime import datetime

SECRETS_PATH = os.path.join(".streamlit", "secrets.toml")

def get_token(username, access_key):
    # ... (Esta función no cambia, la dejamos como está)
    url = "https://api.siigo.com/auth"
    payload = {"username": username, "access_key": access_key}
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, json=payload, headers=headers)
    if response.status_code == 200:
        return response.json().get('access_token')
    else:
        print(f"❌ Error de autenticación: {response.status_code} - {response.text}")
        return None

def get_invoices(username, access_key, start_date, end_date):
    """
    Obtiene las facturas de Siigo para un rango de fechas, manejando paginación.
    """
    token = get_token(username, access_key)
    if not token:
        return None

    all_invoices = []
    page = 1
    
    # Formateamos las fechas al formato que pide Siigo (YYYY-MM-DD)
    start_date_str = start_date.strftime('%Y-%m-%d')
    end_date_str = end_date.strftime('%Y-%m-%d')
    
    print(f"Buscando facturas desde {start_date_str} hasta {end_date_str}...")

    while True:
        url = f"https://api.siigo.com/v1/invoices?date_start={start_date_str}&date_end={end_date_str}&page={page}"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
            "Partner-Id": "madamesucreeDashboard"
        }
        
        response = requests.get(url, headers=headers)

        if response.status_code != 200:
            print(f"❌ Error al obtener facturas en la página {page}: {response.status_code} - {response.text}")
            break

        data = response.json()
        invoices_on_page = data.get('results', [])
        
        if not invoices_on_page:
            print("No se encontraron más facturas. Proceso completado.")
            break # Si no hay más resultados, salimos del bucle
        
        all_invoices.extend(invoices_on_page)
        print(f"Página {page} cargada, {len(invoices_on_page)} facturas encontradas. Total acumulado: {len(all_invoices)}")
        
        # Siigo nos indica si hay más páginas en su respuesta
        if not data.get('pagination') or not data['pagination'].get('next'):
            print("Última página alcanzada.")
            break

        page += 1

    return {'results': all_invoices} # Devolvemos un diccionario similar al original

