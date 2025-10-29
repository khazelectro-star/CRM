import pandas as pd
import re

# خواندن فایل اکسل
df = pd.read_excel('person.xlsx')

print("تعداد کل رکوردها:", len(df))
print("\n" + "="*70 + "\n")

# بررسی رکوردهایی که نام مشتری خالی است
empty_first_name = df['نام مشتری'].isna() | (df['نام مشتری'].astype(str).str.strip() == '')
print(f"تعداد رکوردهایی که نام مشتری خالی است: {empty_first_name.sum()}")

# نمایش نمونه‌هایی که نام خالی است
print("\nنمونه رکوردهایی که نام مشتری خالی است:")
sample = df[empty_first_name][['کد دیدار مشتری', 'نام مشتری', 'نام خانوادگی مشتری']].head(20)
print(sample.to_string())

print("\n" + "="*70 + "\n")

# تابع برای تفکیک نام و نام خانوادگی
def split_full_name(last_name_field):
    """
    اگر در فیلد نام خانوادگی، نام و نام خانوادگی با فاصله وارد شده باشد، آنها را جدا می‌کند
    """
    if pd.isna(last_name_field):
        return None, None
    
    text = str(last_name_field).strip()
    
    if not text:
        return None, None
    
    # اگر فاصله وجود داشت، تفکیک کن
    parts = text.split()
    
    if len(parts) >= 2:
        # اولین کلمه = نام، بقیه = نام خانوادگی
        first_name = parts[0]
        last_name = ' '.join(parts[1:])
        return first_name, last_name
    else:
        # فقط یک کلمه است، همان را به عنوان نام خانوادگی نگه دار
        return None, text

# ایجاد کپی از دیتافریم
df_fixed = df.copy()

# شمارنده تغییرات
changes_count = 0

# پردازش رکوردها
for idx, row in df_fixed.iterrows():
    # اگر نام مشتری خالی است
    if pd.isna(row['نام مشتری']) or str(row['نام مشتری']).strip() == '':
        # بررسی نام خانوادگی
        last_name = row['نام خانوادگی مشتری']
        
        if not pd.isna(last_name) and str(last_name).strip() != '':
            first_name, new_last_name = split_full_name(last_name)
            
            # اگر تفکیک انجام شد
            if first_name is not None:
                df_fixed.at[idx, 'نام مشتری'] = first_name
                df_fixed.at[idx, 'نام خانوادگی مشتری'] = new_last_name
                changes_count += 1
                
                print(f"ردیف {idx + 2}: '{last_name}' -> نام: '{first_name}' | نام خانوادگی: '{new_last_name}'")

print("\n" + "="*70 + "\n")
print(f"تعداد رکوردهای اصلاح شده: {changes_count}")

# ذخیره فایل جدید
output_file = 'person_fixed.xlsx'
df_fixed.to_excel(output_file, index=False)
print(f"\nفایل اصلاح شده در '{output_file}' ذخیره شد.")

# نمایش مقایسه قبل و بعد
print("\n" + "="*70 + "\n")
print("مقایسه قبل و بعد (نمونه):")
comparison = df_fixed[df_fixed['نام مشتری'].notna()][['کد دیدار مشتری', 'نام مشتری', 'نام خانوادگی مشتری']].head(10)
print(comparison.to_string())
