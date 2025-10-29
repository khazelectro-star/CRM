import pandas as pd
import re

# خواندن فایل Excel
df = pd.read_excel('customers list.xlsx')

# ایجاد ستون‌های جدید
df['نام'] = ''
df['نام خانوادگی'] = ''
df['نام شرکت'] = ''

# کلمات کلیدی شرکت‌ها
company_keywords = [
    'شرکت', 'موسسه', 'سازمان', 'بنياد', 'گروه', 'هلدينگ', 'کارخانه',
    'فروشگاه', 'بانک', 'بيمه', 'تعاوني', 'اتحاديه', 'انجمن', 'مرکز',
    'آژانس', 'دفتر', 'کانون', 'صندوق', 'پايگاه', 'مجتمع', 'گستر',
    'پخش', 'توليد', 'صنعت', 'تجارت', 'خدمات', 'فني', 'مهندسي',
    'ساختمان', 'راه', 'آب', 'برق', 'نفت', 'گاز', 'معدن', 'کشاورزي'
]

def is_company(text):
    """بررسی اینکه آیا متن نام شرکت است"""
    if pd.isna(text):
        return False
    text_lower = str(text).lower()
    return any(keyword in text_lower for keyword in company_keywords)

def split_name(text):
    """تفکیک نام و نام خانوادگی"""
    if pd.isna(text):
        return '', '', ''
    
    text = str(text).strip()
    
    # اگر شرکت است
    if is_company(text):
        return '', '', text
    
    # تفکیک نام و نام خانوادگی
    parts = text.split()
    
    if len(parts) == 0:
        return '', '', ''
    elif len(parts) == 1:
        return parts[0], '', ''
    elif len(parts) == 2:
        return parts[0], parts[1], ''
    else:
        # اگر بیشتر از 2 کلمه بود، اولی نام و بقیه نام خانوادگی
        return parts[0], ' '.join(parts[1:]), ''

# پردازش هر سطر
for idx, row in df.iterrows():
    name, family, company = split_name(row['شرح تفصيلي'])
    df.at[idx, 'نام'] = name
    df.at[idx, 'نام خانوادگی'] = family
    df.at[idx, 'نام شرکت'] = company

# ذخیره فایل جدید
output_file = 'customers_list_updated.xlsx'
df.to_excel(output_file, index=False)

print(f"✓ فایل جدید ذخیره شد: {output_file}")
print(f"\nآمار:")
print(f"  تعداد کل: {len(df)}")
print(f"  افراد: {len(df[df['نام شرکت'] == ''])}")
print(f"  شرکت‌ها: {len(df[df['نام شرکت'] != ''])}")

# نمایش نمونه
print(f"\nنمونه افراد:")
print(df[df['نام شرکت'] == ''][['شرح تفصيلي', 'نام', 'نام خانوادگی']].head(10))

print(f"\nنمونه شرکت‌ها:")
print(df[df['نام شرکت'] != ''][['شرح تفصيلي', 'نام شرکت']].head(10))
