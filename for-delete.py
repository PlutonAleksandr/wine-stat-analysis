import pandas as pd

# --- Настройки ---
input_file = "WineQT.csv"         # Имя исходного файла
output_file = "last_WineQT.csv"       # Имя файла для сохранения
column_to_drop = "Id"   # Укажи название столбца, который нужно удалить

try:
    # Загрузка CSV
    df = pd.read_csv(input_file)

    # Проверка, есть ли столбец
    if column_to_drop in df.columns:
        df.drop(columns=[column_to_drop], inplace=True)
        print(f"Столбец '{column_to_drop}' удалён.")
    else:
        print(f"Столбец '{column_to_drop}' не найден.")

    # Сохранение
    df.to_csv(output_file, index=False)
    print(f"Файл сохранён как '{output_file}'.")

except Exception as e:
    print(f"Ошибка: {e}")
