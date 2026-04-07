import pandas as pd
import os


def get_crit_t(value: int, alpha: float = 0.05, table_path: str = None) -> float:
    """
    Возвращает критическое значение t (t_crit) для заданной степени свободы и уровня значимости.

    :param value: Степени свободы (k), будет выбрано ближайшее значение меньшее или равное.
    :param alpha: Уровень значимости (например, 0.05, 0.01, 0.001).
    :param table_path: Абсолютный или относительный путь к файлу t-критических значений.
                       По умолчанию ищет рядом с этим скриптом.
    :return: Критическое значение t.
    """
    if table_path is None:
        # Определяем путь относительно текущего файла (надежно при любом запуске)
        base_dir = os.path.dirname(os.path.abspath(__file__))
        table_path = os.path.join(base_dir, "t_crit.csv")

    try:
        table = pd.read_csv(table_path)
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл не найден: {table_path}")

    alpha_col = f"p={alpha}"
    if alpha_col not in table.columns:
        raise ValueError(
            f"Уровень значимости {alpha} не найден в таблице. "
            f"Доступные уровни: {table.columns.tolist()}"
        )

    eligible_rows = table[table['k'] <= value]
    if eligible_rows.empty:
        raise ValueError(f"Нет значений k <= {value} в таблице.")

    return eligible_rows.iloc[-1][alpha_col]
