import pandas as pd
import re
import json

def normalize_phone(phone):
    """
    نرمال‌سازی شماره تلفن برای تطبیق
    - حذف فاصله‌ها و کاراکترهای اضافی
    - تبدیل به رشته
    - حذف صفر ابتدایی برای تطبیق با فایل اصلی
    """
    if pd.isna(phone):
        return None
    
    # تبدیل به رشته و حذف فاصله‌ها
    phone_str = str(phone).strip()
    
    # حذف کاراکترهای غیرعددی
    phone_clean = re.sub(r'[^\d]', '', phone_str)
    
    # اگر شماره با 0 شروع می‌شود، آن را حذف کن
    if phone_clean.startswith('0'):
        phone_clean = phone_clean[1:]
    
    # اگر شماره با 98 شروع می‌شود (کد کشور)، آن را حذف کن
    if phone_clean.startswith('98'):
        phone_clean = phone_clean[2:]
    
    return phone_clean if phone_clean and len(phone_clean) >= 7 else None

def parse_other_phones(other_phones_str):
    """
    پارس کردن شماره‌های تلفن دیگر شرکت که به صورت JSON ذخیره شده
    """
    if pd.isna(other_phones_str):
        return []
    
    try:
        # تلاش برای پارس کردن JSON
        data = json.loads(other_phones_str)
        phones = []
        if isinstance(data, list):
            for item in data:
                if 'شماره' in item:
                    phones.append(item['شماره'])
        return phones
    except:
        # اگر JSON نیست، به عنوان رشته معمولی برمی‌گردانیم
        return [str(other_phones_str)]

def add_detail_codes_to_companies():
    """
    اضافه کردن کدهای تفصیلی از فایل orginal به فایل company_fixed
    """
    print("در حال خواندن فایل‌ها...")
    
    # خواندن فایل‌ها
    df_original = pd.read_excel('orginal.xlsx')
    df_company = pd.read_excel('company_fixed.xlsx')
    
    print(f"فایل اصلی: {df_original.shape[0]} رکورد")
    print(f"فایل شرکت‌ها: {df_company.shape[0]} رکورد")
    
    # ایجاد ستون کد تفصیلی در فایل شرکت‌ها
    df_company['کد تفصیلی'] = None
    
    # ایجاد دیکشنری برای جستجوی سریع بر اساس شماره تلفن
    phone_to_code = {}
    
    print("\nدر حال پردازش فایل اصلی...")
    for idx, row in df_original.iterrows():
        phone = row['تلفن']
        code = row['کدتفصيلي']
        
        # نرمال‌سازی شماره تلفن
        normalized_phone = normalize_phone(phone)
        
        if normalized_phone and len(normalized_phone) >= 7:  # حداقل طول شماره
            phone_to_code[normalized_phone] = code
    
    print(f"تعداد شماره‌های تلفن معتبر در فایل اصلی: {len(phone_to_code)}")
    
    # تطبیق شماره‌های تلفن در فایل شرکت‌ها
    matched_count = 0
    
    print("\nدر حال تطبیق شماره‌های تلفن شرکت‌ها...")
    
    for idx, row in df_company.iterrows():
        matched = False
        
        # بررسی ستون "تلفن شرکت"
        if 'تلفن شرکت' in df_company.columns:
            phone = row['تلفن شرکت']
            normalized_phone = normalize_phone(phone)
            
            if normalized_phone and normalized_phone in phone_to_code:
                df_company.at[idx, 'کد تفصیلی'] = phone_to_code[normalized_phone]
                matched_count += 1
                matched = True
        
        # اگر تطبیق CSV نکرد و ستون "تلفن های دیگر شرکت" وجود دارد
        if not matched and 'تلفن های دیگر شرکت' in df_company.columns:
            other_phones_data = row['تلفن های دیگر شرکت']
            if not pd.isna(other_phones_data):
                # پارس کردن شماره‌های دیگر
                other_phones = parse_other_phones(other_phones_data)
                
                # بررسی هر شماره
                for phone in other_phones:
                    normalized_phone = normalize_phone(phone)
                    if normalized_phone and normalized_phone in phone_to_code:
                        df_company.at[idx, 'کد تفصیلی'] = phone_to_code[normalized_phone]
                        matched_count += 1
                        matched = True
                        break
    
    print(f"\nتعداد شرکت‌های تطبیق یافته: {matched_count}")
    print(f"درصد تطبیق: {(matched_count / len(df_company)) * 100:.2f}%")
    
    # ذخیره فایل جدید
    output_file = 'company_with_codes.xlsx'
    df_company.to_excel(output_file, index=False)
    print(f"\nفایل جدید ذخیره شد: {output_file}")
    
    # نمایش آمار
    print("\n=== آمار نهایی ===")
    print(f"کل شرکت‌ها: {len(df_company)}")
    print(f"شرکت‌های با کد تفصیلی: {df_company['کد تفصیلی'].notna().sum()}")
    print(f"شرکت‌های بدون کد تفصیلی: {df_company['کد تفصیلی'].isna().sum()}")
    
    # نمایش نمونه‌هایی از تطبیق‌های موفق
    matched_samples = df_company[df_company['کد تفصیلی'].notna()][
        ['نام شرکت', 'تلفن شرکت', 'کد تفصیلی']
    ].head(10)
    
    print("\nنمونه‌هایی از تطبیق‌های موفق:")
    print(matched_samples.to_string(index=False))
    
    # نمایش نمونه‌هایی که تطبیق نشده‌اند
    unmatched_samples = df_company[df_company['کد تفصیلی'].isna()][
        ['نام شرکت', 'تلفن شرکت']
    ].head(10)
    
    print("\nنمونه‌هایی از شرکت‌های بدون تطبیق:")
    print(unmatched_samples.to_string(index=False))
    
    return df_company

if __name__ == "__main__":
    try:
        result_df = add_detail_codes_to_companies()
        print("\n✓ عملیات با موفقیت انجام شد!")
    except Exception as e:
        print(f"خطا: {e}")
        import traceback
        traceback.print_exc()
