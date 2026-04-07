import pandas as pd
import json

def json_to_excel(json_file, excel_file):
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    df = pd.json_normalize(data)  # Преобразование JSON в DataFrame
    df.to_excel(excel_file, index=False)  # Сохранение в Excel

    print(f"Файл {excel_file} успешно создан.")

# Пример использования
json_to_excel("data.json", "output.xlsx")
