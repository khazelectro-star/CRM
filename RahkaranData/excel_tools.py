import pandas as pd
import sys

file_path = 'customers list.xlsx'
df = pd.read_excel(file_path)

def show_info():
    print(f"تعداد کل مشتریان: {len(df)}")
    print(f"ستون‌ها: {', '.join(df.columns)}")
    
def search_customer(keyword):
    result = df[df['شرح تفصيلي'].str.contains(keyword, case=False, na=False)]
    print(f"\nنتایج جستجو برای '{keyword}': {len(result)} مورد")
    print(result.to_string(index=False))

def get_by_code(code):
    result = df[df['کدتفصيلي'] == int(code)]
    if not result.empty:
        print(result.to_string(index=False))
    else:
        print(f"مشتری با کد {code} یافت نشد")

def export_to_csv():
    df.to_csv('customers_list.csv', index=False, encoding='utf-8-sig')
    print("فایل CSV ذخیره شد: customers_list.csv")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("استفاده:")
        print("  py excel_tools.py info")
        print("  py excel_tools.py search <کلمه>")
        print("  py excel_tools.py code <کد>")
        print("  py excel_tools.py csv")
    else:
        cmd = sys.argv[1]
        if cmd == "info":
            show_info()
        elif cmd == "search" and len(sys.argv) > 2:
            search_customer(sys.argv[2])
        elif cmd == "code" and len(sys.argv) > 2:
            get_by_code(sys.argv[2])
        elif cmd == "csv":
            export_to_csv()
