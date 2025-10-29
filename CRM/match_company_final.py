import pandas as pd
import re

def normalize_phone(phone):
    """
    نرمال‌سازی شماره تلفن
    """
    if pd.isna(phone):
        return None
    
    phone_str = str(phone).strip()
    phone_clean = re.sub(r'[^\d]', '', phone_str)
    
    # حذف صفر ابتدایی
    if phone_clean.startswith('0'):
        phone_clean = phone_clean[1:]
    
    # حذف کد کشور
    if phone_clean.startswith('98'):
        phone_clean = phone_clean[2:]
    
    return phone_clean if phone_clean and len(phone_clean) >= 7 else None

def find_phones_in_text(text):
    """
    پیدا کردن تمام شماره‌های تلفن در یک متن
    """
    if pd.isna(text):
        return []
    
    text_str = str(text)
    # پیدا کردن اعداد 7 تا 13 رقمی
    phones = re.findall(r'\d{7,13}', text_str)
    return [normalize_phone(p) for p in phones if normalize_phone(p)]

def add_detail_codes_to_companies_final():
    """
    نسخه بهبود یافته اضافه کردن کدهای تفصیلی
    """
    print("در حال خواندن فایل‌ها...")
    
    df_original = pd.read_excel('orginal.xlsx')
    df_company = pd.read_excel('company_fixed.xlsx')
    
    print(f"فایل اصلی: {df_original.shape[0]} رکورد")
    print(f"فایل شرکت‌ها: {df_company.shape[0]} رکورد")
    
    # ایجاد ستون کد تفصیلی
    df_company['کد تفصیلی'] = None
    
    # دیکشنری: شماره تلفن → کد تفصیلی
    phone_to_code = {}
    
    print("\nدر حال پردازش فایل اصلی...")
    for idx, row in df_original.iterrows():
        phone = row['تلفن']
        code = row['کدتفصيلي']
        
        normalized_phone = normalize_phone(phone)
        if normalized_phone and len(normalized_phone) >= 7:
            phone_to_code[normalized_phone] = code
    
    print(f"تعداد شماره‌های تلفن معتبر: {len(phone_to_code)}")
    
    matched_count = 0
    
    print("\nدر حال تطبیق...")
    
    for idx, row in df_company.iterrows():
        matched = False
        
        # بررسی تلفن شرکت
        if 'تلفن شرکت' in df_company.columns:
            phone = row['تلفن شرکت']
            if not pd.isna(phone):
                # استخراج تمام شماره‌ها از این فیلد
                phones_in_field = find_phones_in_text(str(phone))
                
                for p in phones_in_field:
                    if p in phone_to_code:
                        df_company.at[idx, 'کد تفصیلی'] = phone_to_code[p]
                        matched_count += 1
                        matched = True
                        break
        
        # بررسی تلفن های دیگر شرکت
        if not matched and 'تلفن های دیگر شرکت' in df_company.columns:
            other_phones = row['تلفن های دیگر شرکت']
            if not pd.isna(other_phones):
                phones_in_field = find_phones_in_text(str(other_phones))
                
                for p in phones_in_field:
                    if p in phone_to_code:
                        df_company.at[idx, 'کد تفصیلی'] = phone_to_code[p]
                        matched_count += 1
                        matched = True
                        break
        
        # بررسی فکس
        if not matched and 'فکس' in df_company.columns:
            fax = row['فکس']
            if not pd.isna(fax):
                phones_in_field = find_phones_in_text(str(fax))
                
                for p in phones_in_field:
                    if p in phone_to_code:
                        df_company.at[idx, 'کد تفصیلی'] = phone_to_code[p]
                        matched_count += 1
                        matched = True
                        break
    
    print(f"\nتعداد شرکت‌های تطبیق یافته: {matched_count}")
    print(f"درصد تطبیق: {(matched_count / len(df_company)) * 100:.2f}%")
    
    # ذخیره
    output_file = 'company_with_codes.xlsx'
    df_company.to_excel(output_file, index=False)
    print(f"\nفایل ذخیره شد: {output_file}")
    
    # آمار
    print("\n=== آمار ===")
    print(f"کل شرکت‌ها: {len(df_company)}")
    print(f"با کد تفصیلی: {df_company['کد تفصیلی'].notna().sum()}")
    print(f"بدون کد تفصیلی: {df_company['کد تفصیلی'].isna().sum()}")
    
    # نمونه تطبیق شده
    matched = df_company[df_company['کد تفصیلی'].notna()][
        ['نام شرکت', 'تلفن شرکت', 'کد تفصیلی']
    ].head(15)
    
    print("\nتطبیق‌های موفق:")
    print(matched.to_string(index=False))
    
    # نمونه بدون تطبیق
    unmatched = df_company[df_company['کد تفصیلی'].isna()][
        ['نام شرکت', 'تلفن شرکت']
    ].head(15)
    
    print("\nبدون تطبیق:")
    print(unmatched.to_string(index=False))
    
    return df_company

if __name__ == "__main__":
    try:
        result_df = add_detail_codes_to_companies_final()
        print("\n✓ انجام شد!")
    except Exception as e:
        print(f"خطا: {e}")
        import traceback
        traceback.print_exc()
