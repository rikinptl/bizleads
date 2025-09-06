import pandas as pd
import os

def clean_data_for_excel(data):
    """Clean data to remove unwanted characters that cause issues in Excel"""
    if isinstance(data, str):
        # Remove black dots and other problematic characters
        cleaned = data.replace('⚫', ' • ')  # Replace black dot with bullet
        cleaned = cleaned.replace('•', ' • ')  # Ensure consistent bullet formatting
        cleaned = cleaned.replace('  ', ' ')  # Remove double spaces
        cleaned = cleaned.strip()  # Remove leading/trailing whitespace
        return cleaned
    return data

def convert_csv_to_excel(csv_file="thomasnet_product_results.csv"):
    """Convert CSV file to Excel format"""
    try:
        if not os.path.exists(csv_file):
            print(f"❌ CSV file '{csv_file}' not found!")
            return False
        
        # Read CSV file
        df = pd.read_csv(csv_file, encoding='utf-8')
        print(f"✅ Loaded CSV file with {len(df)} rows and {len(df.columns)} columns")
        
        # Clean the data to remove problematic characters
        print("🧹 Cleaning data for Excel compatibility...")
        for column in df.columns:
            if df[column].dtype == 'object':  # String columns
                df[column] = df[column].astype(str).apply(clean_data_for_excel)
        print("✅ Data cleaned - removed black dots (⚫) and cleaned formatting")
        
        # Create Excel file
        excel_file = csv_file.replace('.csv', '.xlsx')
        
        # Try different Excel engines
        engines_to_try = ['xlsxwriter', 'openpyxl']
        
        for engine in engines_to_try:
            try:
                df.to_excel(excel_file, index=False, engine=engine)
                print(f"✅ Successfully converted to Excel using {engine} engine")
                print(f"📄 Excel file saved as: {excel_file}")
                return True
            except Exception as e:
                print(f"⚠️ Failed with {engine} engine: {e}")
                continue
        
        print("❌ All Excel engines failed. CSV file is still available.")
        return False
        
    except Exception as e:
        print(f"❌ Error converting CSV to Excel: {e}")
        return False

if __name__ == "__main__":
    print("🔄 Converting CSV to Excel...")
    convert_csv_to_excel()

