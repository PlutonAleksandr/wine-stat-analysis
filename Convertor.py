import pandas as pd
import panel as pn
pn.extension()

# Основная функция конвертации
def convert_file(input_path, output_path, read_encoding, write_encoding, direction):
    try:
        if direction == 'Excel → CSV':
            df = pd.read_excel(input_path)
            df.to_csv(output_path, index=False, encoding=write_encoding)
        elif direction == 'CSV → Excel':
            df = pd.read_csv(input_path, encoding=read_encoding)
            df.to_excel(output_path, index=False)
        return f"✅ Файл успешно конвертирован: {output_path}"
    except Exception as e:
        return f"❌ Ошибка при конвертации: {e}"

# Виджеты
file_input = pn.widgets.FileInput(name="Выберите файл", accept=".csv,.xls,.xlsx")
direction_select = pn.widgets.RadioButtonGroup(
    name='Направление',
    options=['Excel → CSV', 'CSV → Excel'],
    button_type='primary'
)
read_encoding_select = pn.widgets.Select(
    name="Кодировка чтения",
    options=["utf-8", "cp1251", "utf-16", "latin1"],
    value="utf-8"
)
write_encoding_select = pn.widgets.Select(
    name="Кодировка записи",
    options=["utf-8", "cp1251", "utf-16", "latin1"],
    value="utf-8"
)
output_filename = pn.widgets.TextInput(name="Имя выходного файла", placeholder="output.csv или output.xlsx")

convert_button = pn.widgets.Button(name="🚀 Конвертировать", button_type="success")
output_display = pn.pane.Markdown("")

# Обработчик
def run_conversion(event):
    if not file_input.value or not output_filename.value:
        output_display.object = "⚠️ Пожалуйста, выберите файл и введите имя выходного файла."
        return

    file_bytes = file_input.value
    input_path = f"/tmp/input_file"
    with open(input_path, "wb") as f:
        f.write(file_bytes)

    result = convert_file(
        input_path=input_path,
        output_path=output_filename.value,
        read_encoding=read_encoding_select.value,
        write_encoding=write_encoding_select.value,
        direction=direction_select.value
    )
    output_display.object = f"### {result}"

convert_button.on_click(run_conversion)

# Интерфейс
app = pn.Column(
    "## 🔁 Конвертер Excel ⇄ CSV с выбором кодировки",
    file_input,
    direction_select,
    read_encoding_select,
    write_encoding_select,
    output_filename,
    convert_button,
    output_display
)

app.servable()

# panel serve converter.py
