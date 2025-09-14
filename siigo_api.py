import streamlit as st
import requests
import toml
import os

SECRETS_PATH = os.path.join(".streamlit", "secrets.toml")

def get_token(username, access_key):
    """Se conecta a la API de Siigo para obtener un token de autenticación."""
    url = "https://api.siigo.com/auth"
    payload = {
        "username": username,
        "access_key": access_key
    }
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, json=payload, headers=headers)

    if response.status_code == 200:
        print("✅ Autenticación exitosa con Siigo.")
        token_data = response.json()
        return token_data.get('access_token')
    else:
        print(f"❌ Error de autenticación: {response.status_code}")
        print(response.text)
        return None

def get_invoices(username, access_key):
    """Obtiene las facturas de Siigo usando un token de acceso."""
    # ----- CORRECCIÓN AQUÍ -----
    # La variable que pasamos a get_token() debe ser la misma que recibe la función
    token = get_token(username, access_key)
    if not token:
        return None

    url = "https://api.siigo.com/v1/invoices"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
        "Partner-Id": "madamesucreeDashboard"
    }
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        print("✅ Datos de facturas obtenidos correctamente.")
        return response.json()
    else:
        print(f"❌ Error al obtener facturas: {response.status_code}")
        print(response.text)
        return None

if __name__ == "__main__":
    print("Iniciando prueba de conexión con Siigo API...")
    try:
        secrets = toml.load(SECRETS_PATH)
        siigo_user = secrets["siigo_username"]
        siigo_key = secrets["siigo_access_key"]

        # ----- CORRECCIÓN AQUÍ -----
        # Pasamos las variables correctas a la función
        invoices_data = get_invoices(username=siigo_user, access_key=siigo_key)
    
        if invoices_data:
            results = invoices_data.get('results', [])
            print(f"\nSe encontraron {len(results)} facturas.")
            
            if results:
                print("\nEjemplo de datos de la primera factura:")
                print(results[0])
    except FileNotFoundError:
        print(f"❌ ERROR CRÍTICO: No se encontró el archivo de secretos en la ruta '{SECRETS_PATH}'")
    except KeyError:
        print(f"❌ ERROR CRÍTICO: El archivo '{SECRETS_PATH}' no contiene las claves correctas.")