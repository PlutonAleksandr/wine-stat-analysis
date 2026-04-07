import pandas as pd

def convert_xls_to_csv(input_xls, output_csv):
    """Конвертирует XLS(X) в CSV."""
    df = pd.read_excel(input_xls)
    df.to_csv(output_csv, index=False)
    print(f"Файл {input_xls} успешно конвертирован в {output_csv}")

def convert_csv_to_xls(input_csv, output_xls):
    """Конвертирует CSV в XLSX."""
    df = pd.read_csv(input_csv)
    df.to_excel(output_xls, index=False)
    print(f"Файл {input_csv} успешно конвертирован в {output_xls}")

# Примеры использования
# name = 'ДанныеМатСтат.xlsx'
name = 'Turukin.xlsx.csv.xlsx'
convert_xls_to_csv(name, f"{name}.csv")
# convert_csv_to_xls(name, f"{name}.xlsx")
