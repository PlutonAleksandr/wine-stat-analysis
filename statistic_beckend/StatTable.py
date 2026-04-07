import pandas as pd
import panel as pn


class StringTable:
    def __init__(self, data):
        """
        Принимает pandas DataFrame или словарь и создает таблицу.
        """
        if isinstance(data, dict):
            self.df = pd.DataFrame(data)
        elif isinstance(data, pd.DataFrame):
            self.df = data
        else:
            raise ValueError("Ожидается pandas DataFrame или словарь с данными.")

    def display(self, w:int=800, h:int=400):
        """
        Отображает таблицу с помощью панели Panel.

        :param w: width
        :param h: height
        """
        return pn.widgets.DataFrame(self.df, name="Таблица данных", width=w, height=h)

    def __str__(self):
        pd.options.display.max_rows = None  # Показывать все строки
        pd.options.display.max_columns = None  # Показывать все столбцы
        return self.df.to_string()

    def __repr__(self):
        return f"_________StringTable_________\n{self.df}\n__________________"

    @staticmethod
    def create_any_table(data, name_rows, name_columns):
        return StringTable(pd.DataFrame(data, index=name_rows, columns=name_columns))


