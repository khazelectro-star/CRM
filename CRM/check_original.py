import pandas as pd

# خواندن فایل
df = pd.read_excel('orginal.xlsx')

print("ابعاد فایل:", df.shape)
print("\nنام ستون‌ها:")
for i, col in enumerate(df.columns):
    print(f"{i+1}. {col}")

print("\n" + "="*80)
print("10 ردیف اول:")
print(df.head(10).to_string())

print("\n" + "="*80)
print("نوع داده‌ها:")
print(df.dtypes)

print("\n" + "="*80)
print("آمار توصیفی:")
print(df.describe())
