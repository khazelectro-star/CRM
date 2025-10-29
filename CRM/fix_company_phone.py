import pandas as pd
import re
import sys
import io
import json

# تنظیم encoding برای console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def clean_phone_number(phone):
    """
    پاک‌سازی شماره تلفن: حذف حروف و کاراکترهای اضافی و اطمینان از شروع با صفر
    """
    if pd.isna(phone) or phone == '':
        return ''
    
    # تبدیل به رشته و حذف فاصله‌ها
    phone_str = str(phone).strip()
    
    # اگر خالی شد، بازگرداندن رشته خالی
    if phone_str == '' or phone_str == 'nan':
        return ''
    
    # حذف تمام حروف و کاراکترهای غیر عددی (به جز صفر تا 9)
    # این شامل نقطه و اعشار هم می‌شود (برای حالتی که به عنوان float ذخیره شده)
    phone_cleaned = re.sub(r'[^0-9]', '', phone_str)
    
    # اگر خالی شد، بازگرداندن رشته خالی
    if phone_cleaned == '':
        return ''
    
    # اگر شماره خیلی طولانی است (بیش از 11 رقم)، احتمالاً چند شماره درهم است
    # فقط 11 رقم اول را نگه داریم
    if len(phone_cleaned) > 11:
        phone_cleaned = phone_cleaned[:11]
    
    # اگر شماره با 0 شروع نمی‌شود و طول آن صحیح است، 0 اضافه کنیم
    # شماره‌های تلفن ایران معمولاً 11 رقم هستند (با 0 اول)
    if not phone_cleaned.startswith('0'):
        # اگر 11 رقم است (ولی بدون صفر)، این مشکل است
        # شماره‌های 11 رقمی ایرانی باید با 0 شروع شوند
        # پس یک صفر به ابتدای 10 رقم اول اضافه می‌کنیم و آخرین رقم حذف می‌شود
        if len(phone_cleaned) == 11:
            phone_cleaned = '0' + phone_cleaned[:10]
        # اگر 10 رقم است، 0 اضافه کنیم
        elif len(phone_cleaned) == 10:
            phone_cleaned = '0' + phone_cleaned
        # اگر 8 رقم است (شماره شهری)، 0 اضافه کنیم
        elif len(phone_cleaned) == 8:
            phone_cleaned = '0' + phone_cleaned
    
    # اگر شماره از 7 رقم کوتاه‌تر است، معتبر نیست
    if len(phone_cleaned) < 7:
        return ''
    
    # اگر شماره بیش از 11 رقم است (که نباید باشد بعد از پردازش بالا)، برش بزنیم
    if len(phone_cleaned) > 11:
        phone_cleaned = phone_cleaned[:11]
    
    return phone_cleaned

def clean_json_phones(phone_json):
    """
    پاک‌سازی شماره تلفن‌ها در فرمت JSON
    """
    if pd.isna(phone_json) or phone_json == '':
        return ''
    
    try:
        # تلاش برای پارس کردن JSON
        phones_list = json.loads(phone_json)
        
        cleaned_list = []
        for item in phones_list:
            if isinstance(item, dict) and 'شماره' in item:
                cleaned_phone = clean_phone_number(item['شماره'])
                if cleaned_phone:
                    cleaned_list.append({
                        'نوع': item.get('نوع', ''),
                        'شماره': cleaned_phone
                    })
        
        if cleaned_list:
            return json.dumps(cleaned_list, ensure_ascii=False)
        else:
            return ''
    except:
        # اگر JSON نبود، به عنوان یک شماره ساده پردازش می‌کنیم
        return clean_phone_number(phone_json)

def process_phone_column(df, phone_col):
    """
    پردازش یک ستون تلفن خاص
    """
    # نمایش نمونه‌هایی قبل از اصلاح
    print(f"\n  نمونه‌هایی از شماره تلفن‌ها قبل از اصلاح:")
    non_empty = df[phone_col].dropna()
    if len(non_empty) > 0:
        print(f"  {non_empty.head(10).tolist()}")
    else:
        print("  (خالی)")
    
    # ذخیره نسخه قبلی برای مقایسه
    df['تلفن_قبلی'] = df[phone_col].astype(str)
    
    # اعمال پاک‌سازی بر اساس نوع ستون
    if 'تلفن های دیگر شرکت' in phone_col:
        df[phone_col] = df[phone_col].apply(clean_json_phones)
    else:
        df[phone_col] = df[phone_col].apply(clean_phone_number)
        # تبدیل به رشته برای حفظ صفر ابتدایی
        df[phone_col] = df[phone_col].astype(str)
        # جایگزینی 'nan' با رشته خالی
        df[phone_col] = df[phone_col].replace('nan', '')
    
    # آمار تغییرات
    changed = df['تلفن_قبلی'] != df[phone_col]
    changed_count = changed.sum()
    print(f"  ✓ تعداد شماره تلفن‌های اصلاح شده در '{phone_col}': {changed_count}")
    
    # نمایش نمونه‌هایی از تغییرات
    if changed_count > 0:
        print(f"  نمونه‌هایی از تغییرات:")
        changes = df[changed][[phone_col, 'تلفن_قبلی']].head(5)
        for idx, row in changes.iterrows():
            print(f"    {row['تلفن_قبلی']} -> {row[phone_col]}")
    
    # نمایش نمونه‌هایی بعد از اصلاح
    print(f"  نمونه‌هایی بعد از اصلاح:")
    non_empty_after = df[phone_col][df[phone_col] != '']
    if len(non_empty_after) > 0:
        print(f"  {non_empty_after.head(10).tolist()}")
    else:
        print("  (خالی)")
    
    # حذف ستون موقت
    df.drop(columns=['تلفن_قبلی'], inplace=True)

def fix_company_phones():
    """
    اصلاح شماره تلفن‌های شرکت در فایل company_with_codes_v1.xlsx
    """
    print("در حال خواندن فایل...")
    
    # خواندن فایل
    df = pd.read_excel('company_with_codes_v1.xlsx', engine='openpyxl')
    
    print(f"✓ فایل خوانده شد: {len(df)} رکورد")
    print(f"  ستون‌ها: {df.columns.tolist()}")
    
    # شناسایی ستون تلفن
    phone_columns = [col for col in df.columns if 'تلفن' in str(col)]
    
    # تبدیل ستون‌های تلفن به رشته برای پردازش صحیح
    for col in phone_columns:
        df[col] = df[col].astype(str).replace('nan', '')
    
    if not phone_columns:
        print("\nخطا: ستون تلفن یافت نشد!")
        print("ستون‌های موجود:", df.columns.tolist())
        return
    
    print(f"\n✓ {len(phone_columns)} ستون تلفن یافت شد: {phone_columns}")
    
    # پردازش تمام ستون‌های تلفن
    for phone_col in phone_columns:
        print(f"\nپردازش ستون: '{phone_col}'")
        process_phone_column(df, phone_col)
    
    # ذخیره فایل اصلاح شده
    output_file = 'company_with_codes_v1.xlsx'
    
    # ذخیره با فرمت صحیح برای ستون‌های تلفن (به عنوان متن)
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Sheet1')
        
        # فرمت ستون‌های تلفن به عنوان متن
        worksheet = writer.sheets['Sheet1']
        for idx, col in enumerate(df.columns):
            if 'تلفن' in col:
                # تبدیل تمام سلول‌های این ستون به متن
                col_letter = chr(65 + idx)  # A, B, C, ...
                for row in range(2, len(df) + 2):  # از ردیف 2 شروع (ردیف 1 هدر)
                    cell = worksheet[f'{col_letter}{row}']
                    if cell.value not in [None, '', 'nan']:
                        cell.number_format = '@'  # فرمت متن
    
    print(f"\n✓ فایل اصلاح شده ذخیره شد: {output_file}")
    
    return df

if __name__ == "__main__":
    try:
        result_df = fix_company_phones()
        print("\n" + "="*60)
        print("✓ عملیات با موفقیت انجام شد!")
        print("="*60)
    except Exception as e:
        print(f"\n❌ خطا: {e}")
        import traceback
        traceback.print_exc()
