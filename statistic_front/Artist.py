import pandas as pd


class Artist:
    color = {
        True: "background-color: lightgreen",
        False: "background-color: lightcoral",
        '-': "background-color: lightgray"
    }

    @staticmethod
    def highlight_by_logic(logic_df):
        return logic_df.map(lambda v: Artist.color[v])

    @staticmethod
    def create_mask_highlight_column_by_logic(df: pd.DataFrame, logic_df: pd.DataFrame, target_col: str):
        # Проверка на наличие столбца
        if target_col not in df.columns:
            raise ValueError(f"Столбец '{target_col}' не найден в DataFrame.")

        styles = pd.DataFrame('', index=df.index, columns=df.columns)

        # Подсветка только одного столбца
        for idx in df.index:
            try:
                if bool(logic_df.at[idx, target_col]):
                    styles.at[idx, target_col] = 'background-color: lightgreen'
                else:
                    styles.at[idx, target_col] = 'background-color: lightcoral'
            except KeyError:
                # Если нет соответствующего значения в logic_df
                continue

        return styles

    @staticmethod
    def highlight_using_a_mask(value_df: pd.DataFrame, bool_df: pd.DataFrame, target_col: str):
        return value_df.style.apply(
            lambda df: Artist.create_mask_highlight_column_by_logic(df, bool_df, target_col),  # передаем через lambda
            axis=None
        )




