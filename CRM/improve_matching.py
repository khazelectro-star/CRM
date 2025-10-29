import pandas as pd
import re

def normalize_phone_advanced(phone):
    """
    نرمال‌سازی پیشرفته شماره تلفن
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

def find_more_matches():
    """
    جستجوی تطبیق‌های بیشتر با روش‌های مختلف
    """
    print("در حال خواندن فایل‌ها...")
    
    # خواندن فایل‌ها
    df_original = pd.read_excel('orginal.xlsx')
    df_person = pd.read_excel('person_with_codes.xlsx')
    
    print(f"فایل اصلی: {df_original.shape[0]} رکورد")
    print(f"فایل مشتریان: {df_person.shape[0]} رکورد")
    
    # ایجاد دیکشنری برای جستجوی سریع بر اساس شماره تلفن
    phone_to_code = {}
    phone_to_code_with_prefix = {}  # با پیشوندهای مختلف
    
    print("\nدر حال پردازش فایل اصلی...")
    for idx, row in df_original.iterrows():
        phone = row['تلفن']
        code = row['کدتفصيلي']
        
        # نرمال‌سازی شماره تلفن
        normalized_phone = normalize_phone_advanced(phone)
        
        if normalized_phone:
            phone_to_code[normalized_phone] = code
            
            # اضافه کردن انواع مختلف پیشوند
            if len(normalized_phone) == 10:  # شماره موبایل
                phone_to_code_with_prefix[normalized_phone] = code
                phone_to_code_with_prefix['0' + normalized_phone] = code
                phone_to_code_with_prefix['98' + normalized_phone] = code
                phone_to_code_with_prefix['+98' + normalized_phone] = code
            elif len(normalized_phone) == 11:  # شماره با صفر ابتدایی
                phone_to_code_with_prefix[normalized_phone] = code
                phone_to_code_with_prefix[normalized_phone[1:]] = code  # بدون صفر ابتدایی
            elif len(normalized_phone) == 13:  # شماره با کد کشور
                phone_to_code_with_prefix[normalized_phone] = code
                phone_to_code_with_prefix[normalized_phone[2:]] = code  # بدون کد کشور
                phone_to_code_with_prefix['0' + normalized_phone[2:]] = code  # با صفر ابتدایی
    
    print(f"تعداد شماره‌های تلفن معتبر در فایل اصلی: {len(phone_to_code)}")
    print(f"تعداد انواع مختلف شماره‌ها (با پیشوند): {len(phone_to_code_with_prefix)}")
    
    # تطبیق شماره‌های تلفن در فایل مشتریان
    matched_count = 0
    phone_columns = ['تلفن همراه مشتری', 'تلفن ثابت مشتری', 'تلفن ثابت شرکت']
    
    print("\nدر حال تطبیق شماره‌های تلفن...")
    
    for idx, row in df_person.iterrows():
        # اگر قبلاً کد تفصیلی دارد، رد کن
        if not pd.isna(row['کد تفصیلی']):
            continue
            
        matched = False
        
        # بررسی هر ستون تلفن
        for phone_col in phone_columns:
            if phone_col in df_person.columns:
                phone = row[phone_col]
                normalized_phone = normalize_phone_advanced(phone)
                
                if normalized_phone:
                    # جستجو در دیکشنری اصلی
                    if normalized_phone in phone_to_code:
                        df_person.at[idx, 'کد تفصیلی'] = phone_to_code[normalized_phone]
                        matched_count += 1
                        matched = True
                        break
                    
                    # جستجو در دیکشنری با پیشوندهای مختلف
                    if normalized_phone in phone_to_code_with_prefix:
                        df_person.at[idx, 'کد تفصیلی'] = phone_to_code_with_prefix[normalized_phone]
                        matched_count += 1
                        matched = True
                        break
        
        # اگر هیچ شماره‌ای تطبیق نکرد، بررسی ستون "تلفن های دیگر مشتری"
        if not matched and 'تلفن های دیگر مشتری' in df_person.columns:
            other_phones = row['تلفن های دیگر مشتری']
            if not pd.isna(other_phones):
                # اگر چند شماره با جداکننده ذخیره شده باشد
                phones_list = str(other_phones).split(',')
                for phone in phones_list:
                    normalized_phone = normalize_phone_advanced(phone)
                    if normalized_phone:
                        if normalized_phone in phone_to_code:
                            df_person.at[idx, 'کد تفصیلی'] = phone_to_code[normalized_phone]
                            matched_count += 1
                            matched = True
                            break
                        elif normalized_phone in phone_to_code_with_prefix:
                            df_person.at[idx, 'کد تفصیلی'] = phone_to_code_with_prefix[normalized_phone]
                            matched_count += 1
                            matched = True
                            break
    
    print(f"\nتعداد مشتریان تطبیق یافته جدید: {matched_count}")
    
    # ذخیره فایل جدید
    output_file = 'person_with_codes_improved.xlsx'
    df_person.to_excel(output_file, index=False)
    print(f"\nفایل بهبود یافته ذخیره شد: {output_file}")
    
    # نمایش آمار نهایی
    print("\n=== آمار نهایی ===")
    print(f"کل مشتریان: {len(df_person)}")
    print(f"مشتریان با کد تفصیلی: {df_person['کد تفصیلی'].notna().sum()}")
    print(f"مشتریان بدون کد تفصیلی: {df_person['کد تفصیلی'].isna().sum()}")
    print(f"درصد تطبیق: {(df_person['کد تفصیلی'].notna().sum() / len(df_person)) * 100:.2f}%")
    
    return df_person

if __name__ == "__main__":
    try:
        result_df = find_more_matches()
        print("\n✓ عملیات بهبود با موفقیت انجام شد!")
    except Exception as e:
        print(f"خطا: {e}")
        import traceback
        traceback.print_exc()
