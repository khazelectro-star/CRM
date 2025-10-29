import pandas as pd

# خواندن فایل Excel
file_path = 'customers list.xlsx'
df = pd.read_excel(file_path)

# نمایش اطلاعات کلی
print(f"تعداد سطرها: {len(df)}")
print(f"تعداد ستون‌ها: {len(df.columns)}")
print(f"\nنام ستون‌ها:")
print(df.columns.tolist())

print(f"\n10 سطر اول:")
print(df.head(10))

print(f"\nخلاصه آماری:")
print(df.describe())
