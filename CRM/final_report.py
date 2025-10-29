import pandas as pd

def generate_final_report():
    """
    تولید گزارش نهایی از نتایج تطبیق
    """
    print("در حال خواندن فایل نهایی...")
    
    # خواندن فایل نهایی
    df = pd.read_excel('person_with_codes.xlsx')
    
    print("=" * 60)
    print("گزارش نهایی تطبیق کدهای تفصیلی")
    print("=" * 60)
    
    # آمار کلی
    total_customers = len(df)
    matched_customers = df['کد تفصیلی'].notna().sum()
    unmatched_customers = df['کد تفصیلی'].isna().sum()
    match_percentage = (matched_customers / total_customers) * 100
    
    print(f"کل مشتریان: {total_customers:,}")
    print(f"مشتریان با کد تفصیلی: {matched_customers:,}")
    print(f"مشتریان بدون کد تفصیلی: {unmatched_customers:,}")
    print(f"درصد تطبیق: {match_percentage:.2f}%")
    
    print("\n" + "=" * 60)
    print("نمونه‌هایی از تطبیق‌های موفق")
    print("=" * 60)
    
    # نمونه‌هایی از تطبیق‌های موفق
    matched_samples = df[df['کد تفصیلی'].notna()][
        ['نام مشتری', 'نام خانوادگی مشتری', 'تلفن همراه مشتری', 'کد تفصیلی']
    ].head(15)
    
    print(matched_samples.to_string(index=False))
    
    print("\n" + "=" * 60)
    print("نمونه‌هایی از مشتریان بدون تطبیق")
    print("=" * 60)
    
    # نمونه‌هایی از مشتریان بدون تطبیق
    unmatched_samples = df[df['کد تفصیلی'].isna()][
        ['نام مشتری', 'نام خانوادگی مشتری', 'تلفن همراه مشتری', 'تلفن ثابت مشتری']
    ].head(15)
    
    print(unmatched_samples.to_string(index=False))
    
    print("\n" + "=" * 60)
    print("آمار کدهای تفصیلی")
    print("=" * 60)
    
    # آمار کدهای تفصیلی
    code_stats = df['کد تفصیلی'].value_counts().head(10)
    print("پرکاربردترین کدهای تفصیلی:")
    print(code_stats)
    
    print("\n" + "=" * 60)
    print("خلاصه")
    print("=" * 60)
    print(f"✓ فایل جدید 'person_with_codes.xlsx' ایجاد شد")
    print(f"✓ {matched_customers:,} مشتری از {total_customers:,} مشتری ({match_percentage:.2f}%) کد تفصیلی دریافت کردند")
    print(f"✓ مشکل صفر ابتدایی شماره‌های تلفن حل شد")
    print(f"✓ کلید ارتباطی: شماره تلفن (نرمال‌سازی شده)")
    
    return df

if __name__ == "__main__":
    try:
        result_df = generate_final_report()
        print("\n✓ گزارش نهایی با موفقیت تولید شد!")
    except Exception as e:
        print(f"خطا: {e}")
        import traceback
        traceback.print_exc()
