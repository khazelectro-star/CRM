import pandas as pd
import sys

try:
    # Read the Excel file
    df = pd.read_excel('orginal.xlsx')
    
    print("=" * 80)
    print("FILE ANALYSIS: orginal.xlsx")
    print("=" * 80)
    
    print(f"\nShape: {df.shape[0]} rows x {df.shape[1]} columns")
    
    print("\nColumn Names:")
    for i, col in enumerate(df.columns, 1):
        print(f"  {i}. {col}")
    
    print("\n" + "=" * 80)
    print("FIRST 15 ROWS:")
    print("=" * 80)
    print(df.head(15).to_string())
    
    print("\n" + "=" * 80)
    print("DATA TYPES:")
    print("=" * 80)
    print(df.dtypes)
    
    print("\n" + "=" * 80)
    print("NULL VALUES:")
    print("=" * 80)
    print(df.isnull().sum())
    
    print("\n" + "=" * 80)
    print("SAMPLE DATA FROM EACH COLUMN:")
    print("=" * 80)
    for col in df.columns:
        print(f"\n{col}:")
        print(f"  Unique values: {df[col].nunique()}")
        print(f"  Sample values: {df[col].dropna().head(5).tolist()}")
    
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
