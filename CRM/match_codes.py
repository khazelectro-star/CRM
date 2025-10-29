import pandas as pd
import re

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
    
    return phone_clean if phone_clean else None

def add_detail_codes():
    """
    اضافه کردن کدهای تفصیلی از فایل orginal به فایل person_fixed
    """
    print("در حال خواندن فایل‌ها...")
    
    # خواندن فایل‌ها
    df_original = pd.read_excel('orginal.xlsx')
    df_person = pd.read_excel('person_fixed.xlsx')
    
    print(f"فایل اصلی: {df_original.shape[0]} رکورد")
    print(f"فایل مشتریان: {df_person.shape[0]} رکورد")
    
    # ایجاد ستون کد تفصیلی در فایل مشتریان
    df_person['کد تفصیلی'] = None
    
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
    
    # تطبیق شماره‌های تلفن در فایل مشتریان
    matched_count = 0
    phone_columns = ['تلفن همراه مشتری', 'تلفن ثابت مشتری', 'تلفن ثابت شرکت']
    
    print("\nدر حال تطبیق شماره‌های تلفن...")
    
    for idx, row in df_person.iterrows():
        matched = False
        
        # بررسی هر ستون تلفن
        for phone_col in phone_columns:
            if phone_col in df_person.columns:
                phone = row[phone_col]
                normalized_phone = normalize_phone(phone)
                
                if normalized_phone and normalized_phone in phone_to_code:
                    df_person.at[idx, 'کد تفصیلی'] = phone_to_code[normalized_phone]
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
                    normalized_phone = normalize_phone(phone)
                    if normalized_phone and normalized_phone in phone_to_code:
                        df_person.at[idx, 'کد تفصیلی'] = phone_to_code[normalized_phone]
                        matched_count += 1
                        break
    
    print(f"\nتعداد مشتریان تطبیق یافته: {matched_count}")
    print(f"درصد تطبیق: {(matched_count / len(df_person)) * 100:.2f}%")
    
    # ذخیره فایل جدید
    output_file = 'person_with_codes.xlsx'
    df_person.to_excel(output_file, index=False)
    print(f"\nفایل جدید ذخیره شد: {output_file}")
    
    # نمایش آمار
    print("\n=== آمار نهایی ===")
    print(f"کل مشتریان: {len(df_person)}")
    print(f"مشتریان با کد تفصیلی: {df_person['کد تفصیلی'].notna().sum()}")
    print(f"مشتریان بدون کد تفصیلی: {df_person['کد تفصیلی'].isna().sum()}")
    
    # نمایش نمونه‌هایی از تطبیق‌های موفق
    matched_samples = df_person[df_person['کد تفصیلی'].notna()][
        ['نام مشتری', 'نام خانوادگی مشتری', 'تلفن همراه مشتری', 'کد تفصیلی']
    ].head(10)
    
    print("\nنمونه‌هایی از تطبیق‌های موفق:")
    print(matched_samples.to_string(index=False))
    
    # نمایش نمونه‌هایی که تطبیق نشده‌اند
    unmatched_samples = df_person[df_person['کد تفصیلی'].isna()][
        ['نام مشتری', 'نام خانوادگی مشتری', 'تلفن همراه مشتری']
    ].head(10)
    
    print("\nنمونه‌هایی از مشتریان بدون تطبیق:")
    print(unmatched_samples.to_string(index=False))
    
    return df_person

if __name__ == "__main__":
    try:
        result_df = add_detail_codes()
        print("\n✓ عملیات با موفقیت انجام شد!")
    except Exception as e:
        print(f"خطا: {e}")
        import traceback
        traceback.print_exc()
