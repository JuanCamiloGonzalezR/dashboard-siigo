import pandas as pd

def test_data_loading(filepath="Ventas23_24_25.xlsx"):
    """
    A focused function to test the data loading and cleaning pipeline.
    """
    print(f"--- Attempting to load file: {filepath} ---")
    
    try:
        # Step 1: Read the CSV with robust parsing options
        df = pd.read_csv(
            filepath, 
            encoding='latin1', 
            engine='python', 
            sep=',', 
            quotechar='"', 
            on_bad_lines='skip'
        )
        print("✅ Step 1: File read successfully.")
        
        # Step 2: Explicitly rename the key columns
        rename_map = {
            'Fecha_creacion': 'date',
            'Categoria': 'category',
            'Nombre': 'product_name',
            'Nombre tercero': 'customer_name',
            'Cantidad': 'quantity',
            'Venta_neta': 'net_sale'
        }
        df.rename(columns=rename_map, inplace=True)
        print("✅ Step 2: Columns renamed successfully.")
        print("Columns after renaming:", df.columns.tolist())

        # Step 3: Convert data types
        df['date'] = pd.to_datetime(df['date'], dayfirst=True, errors='coerce')
        
        numeric_cols = ['quantity', 'net_sale']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', ''), errors='coerce')
        print("✅ Step 3: Data types converted.")

        # Step 4: Drop rows where critical conversions failed
        initial_rows = len(df)
        df.dropna(subset=['date', 'net_sale', 'quantity'], inplace=True)
        final_rows = len(df)
        print(f"✅ Step 4: Invalid rows dropped. (Initial: {initial_rows}, Final: {final_rows})")

        # --- Final Verification ---
        print("\n--- Data Cleaning Complete ---")
        if not df.empty:
            print("Data loaded and cleaned successfully. Displaying info and head:")
            print("\ndf.info():")
            df.info()
            print("\ndf.head():")
            print(df.head())
        else:
            print("\n⚠️ WARNING: The DataFrame is empty after cleaning. Check for format issues in the CSV.")
            
    except FileNotFoundError:
        print(f"❌ ERROR: The file '{filepath}' was not found.")
    except KeyError as e:
        print(f"❌ KeyError: A column was not found. This likely means a name in `rename_map` is incorrect.")
        print(f"   Error details: {e}")
    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")

# --- Run the test ---
if __name__ == "__main__":
    test_data_loading()
