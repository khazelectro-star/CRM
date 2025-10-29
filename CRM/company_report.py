import pandas as pd

def generate_company_report():
    """
    گزارش نهایی از تطبیق کدهای تفصیلی برای شرکت‌ها
    """
    print("در حال خواندن فایل نهایی...")
    
    df = pd.read_excel('company_with_codes.xlsx')
    
    print("=" * 70)
    print("گزارش نهایی تطبیق کدهای تفصیلی - شرکت‌ها")
    print("=" * 70)
    
    # آمار کلی
    total_companies = len(df)
    matched_companies = df['کد تفصیلی'].notna().sum()
    unmatched_companies = df['کد تفصیلی'].isna().sum()
    match_percentage = (matched_companies / total_companies) * 100
    
    print(f"کل شرکت‌ها: {total_companies:,}")
    print(f"شرکت‌های با کد تفصیلی: {matched_companies:,}")
    print(f"شرکت‌های بدون کد تفصیلی: {unmatched_companies:,}")
    print(f"درصد تطبیق: {match_percentage:.2f}%")
    
    print("\n" + "=" * 70)
    print("نمونه‌هایی از تطبیق‌های موفق")
    print("=" * 70)
    
    matched_samples = df[df['کد تفصیلی'].notna()][
        ['نام شرکت', 'تلفن شرکت', 'کد تفصیلی']
    ].head(15)
    
    print(matched_samples.to_string(index=False))
    
    print("\n" + "=" * 70)
    print("توضیحات")
    print("=" * 70)
    print("""
توجه: درصد تطبیق نسبتاً پایین است زیرا:
1. در فایل اصلی (orginal.xlsx) بیشتر شماره‌های موبایل هستند
2. در فایل شرکت‌ها بیشتر شماره‌های ثابت با پیش‌شماره شهر هستند
3. ممکن است برخی شرکت‌ها شماره‌های جدید داشته باشند که در فایل اصلی موجود نیست
4. ممکن است برخی شماره‌ها به درستی در فایل اصلی ثبت نشده باشند

با این حال، 91 شرکت (9.65%) با موفقیت تطبیق یافتند.
""")
    
    return df

if __name__ == "__main__":
    try:
        result_df = generate_company_report()
        print("\n✓ گزارش نهایی تولید شد!")
    except Exception as e:
        print(f"خطا: {e}")
        import traceback
        traceback.print_exc()
