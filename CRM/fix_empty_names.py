import pandas as pd

def fix_empty_names():
    """
    جایگزینی نام‌های خالی با کاراکتر نقطه در فایل person_with_codes_improved.xlsx
    """
    print("در حال خواندن فایل...")
    
    # خواندن فایل
    df = pd.read_excel('person_with_codes_improved.xlsx')
    
    print(f"کل مشتریان: {len(df)}")
    
    # شناسایی مشتریان با نام خالی
    empty_names = df['نام مشتری'].isna() | (df['نام مشتری'].astype(str).str.strip() == '')
    
    print(f"مشتریان با نام خالی: {empty_names.sum()}")
    
    # نمایش نمونه‌هایی از مشتریان بدون نام
    print("\nنمونه‌هایی از مشتریان بدون نام:")
    sample_empty = df[empty_names][['نام مشتری', 'نام خانوادگی مشتری', 'تلفن همراه مشتری']].head(10)
    print(sample_empty.to_string(index=False))
    
    # جایگزینی نام‌های خالی با نقطه
    df.loc[empty_names, 'نام مشتری'] = '.'
    
    print(f"\n✓ {empty_names.sum()} نام خالی با '.' جایگزین شد")
    
    # ذخیره فایل اصلاح شده
    output_file = 'person_with_codes_fixed.xlsx'
    df.to_excel(output_file, index=False)
    print(f"✓ فایل اصلاح شده ذخیره شد: {output_file}")
    
    # بررسی نهایی
    print("\n=== بررسی نهایی ===")
    final_empty = df['نام مشتری'].isna() | (df['نام مشتری'].astype(str).str.strip() == '')
    print(f"مشتریان با نام خالی (بعد از اصلاح): {final_empty.sum()}")
    
    # نمایش نمونه‌هایی از تغییرات
    print("\nنمونه‌هایی از تغییرات:")
    changed_samples = df[df['نام مشتری'] == '.'][['نام مشتری', 'نام خانوادگی مشتری', 'تلفن همراه مشتری']].head(10)
    print(changed_samples.to_string(index=False))
    
    return df

if __name__ == "__main__":
    try:
        result_df = fix_empty_names()
        print("\n✓ عملیات با موفقیت انجام شد!")
    except Exception as e:
        print(f"خطا: {e}")
        import traceback
        traceback.print_exc()
