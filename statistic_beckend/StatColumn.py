import math
import numpy as np
from collections import Counter
import pandas as pd
from scipy import stats
from scipy.stats import boxcox

from statistic_beckend import pirson
from statistic_beckend.StatInterval import Interval

class Column:
    """
    Класс для отображения данных столбца и вычисления статистических характеристик.
    """

    def __init__(self, name: str, data: list[float], decimal_point: int = 3):
        """
        Инициализация столбца.

        :param name: Название столбца
        :param data: Список числовых значений
        :param decimal_point: Количество знаков после запятой для округления
        """
        self.name = name
        self.data = np.round(data, decimal_point).tolist()
        self.decimal_point = decimal_point
        self.max_val = None
        self.min_val = None

    def normalize(self):
        """нормализует столбец, то есть изменяет себя"""
        self.min_val, self.max_val = np.min(self.data), np.max(self.data)
        if self.max_val != self.min_val:
            self.data = [(x - self.min_val) / (self.max_val - self.min_val) for x in self.data]
        else:
            self.data = [0] * len(self.data)

    def normalize_x(self, x):
        return (x - self.min_val) / (self.max_val - self.min_val)

    def get_info_interval_stat(self) -> dict:
        """Вычисляет интервальную статистику"""
        if len(self.data) == 0:
            return None

        x_min = min(self.data)
        x_max = max(self.data)
        n = len(self.data)
        k = math.ceil(1 + 3.322 * math.log10(n))
        x_delta = x_max - x_min
        h = x_delta / k

        intervals = [
            Interval(
                True,
                round(x_min + h * i, self.decimal_point),
                round(x_min + h * (i + 1), self.decimal_point),
                i + 1 == k
            )
            for i in range(k)
        ]

        centers = [round(x_min + (i + 0.5) * h, self.decimal_point) for i in range(k)]
        counts, _ = np.histogram(self.data, bins=k)

        relative_frequencies = [round(count / n, self.decimal_point) for count in counts]
        relative_frequency_density = [round(freq / h, self.decimal_point) for freq in relative_frequencies]

        return {
            "Интервал": intervals,
            "Количество": counts,
            "Центры": centers,
            "Частоты": relative_frequencies,
            "Плотность частот": relative_frequency_density,
            "Длина интервала": h
        }

    def transformation(self) -> bool:
        """
        функция для преобразования столбца с помощью Бокса-Кокса

        в случае неудачи выдаст False
        :return:
        """
        if np.all(np.array(self.data) > 0):
            print(f"Условие выполнилось для столбца '{self.name}'")
            self.data, _ = boxcox(self.data)
            return True

        return False

    @staticmethod
    def check_normal(data, intervals, counts, sample_size):
        """
        Метод для вычисления значений по критериям номральности

        :param data:
        :param intervals:
        :param counts:
        :param sample_size:
        :return:
        """

        arithmetic_mean = np.mean(data)
        standard_deviation = np.std(data, ddof=1)
        chi_square_value_manual = pirson.ksi(intervals, arithmetic_mean, standard_deviation, counts, sample_size)

        return {
            "Пирсон": chi_square_value_manual,
            "Колмогоров-Смирнов": stats.kstest(data, 'norm', args=(arithmetic_mean, standard_deviation)).pvalue,
            "Шапиро-Уилк": stats.shapiro(data).pvalue,
            "Андерсон-Дарлинг": stats.anderson(data, dist='norm').statistic
        }

    def mean(self):
        """Вычисляет среднее значение"""
        return round(np.mean(self.data), self.decimal_point) if self.data else None

    def sorted_data(self):
        """Возвращает отсортированные данные"""
        return sorted(self.data)

    def median(self):
        """Вычисляет медиану"""
        return round(np.median(self.data), self.decimal_point) if self.data else None

    def mode(self):
        """Вычисляет моду (если есть)"""
        if not self.data:
            return None
        most_common = Counter(self.data).most_common(1)
        return most_common[0][0] if most_common else None

    def range_value(self):
        """Вычисляет размах (разницу между максимальным и минимальным значением)"""
        return round(max(self.data) - min(self.data), self.decimal_point) if self.data else None

    def variance_1(self):
        """Вычисляет дисперсию (1-я формула)"""
        return round(np.var(self.data, ddof=1), self.decimal_point) if len(self.data) > 1 else None

    def variance_2(self):
        """Вычисляет дисперсию (2-я формула)"""
        if len(self.data) < 2:
            return None
        mean_x = self.mean()
        mean_x2 = np.mean(np.array(self.data) ** 2)
        return round(mean_x2 - mean_x ** 2, self.decimal_point)

    def std_dev(self):
        """Вычисляет стандартное отклонение"""
        return round(np.sqrt(self.variance_1()), self.decimal_point) if len(self.data) > 1 else None

    def coef_var(self):
        """Вычисляет коэффициент вариации (в процентах)"""
        mean_val = self.mean()
        return round((self.std_dev() / mean_val) * 100, self.decimal_point) if mean_val else None

    def quartiles(self):
        """Вычисляет квартили"""
        if self.data is None or len(self.data) == 0:
            return None
        q1, q3 = np.percentile(self.data, [25, 75])
        return {
            "25-й квартиль": round(q1, self.decimal_point),
            "75-й квартиль": round(q3, self.decimal_point),
        }

    def skewness(self):
        return stats.skew(self.data)

    def kurt(self):
        return stats.kurtosis(self.data, fisher=True)

    def summary(self) -> str:
        """точечный анализ выборки
        вычисление параметров
        Среднее значение, медиана, мода, размах, дисперсия,
        Стандартное отклонение, коэффициент вариации
        25 квартиль, 75 квартиль, асимметрия, эксцесс
        """
        if self.data is None or len(self.data) == 0:
            return "Данные отсутствуют"

        quartiles = self.quartiles()

        return f"""Статистика столбца: {self.name}
            Среднее значение: {self.mean()}
            Медиана: {self.median()}
            Мода: {self.mode()}
            Размах: {self.range_value()}
            Дисперсия (1-я формула): {self.variance_1()}
            Дисперсия (2-я формула): {self.variance_2()}
            Стандартное отклонение: {self.std_dev()}
            Коэффициент вариации: {self.coef_var()}%
            25-й квартиль: {quartiles['25-й квартиль']}
            75-й квартиль: {quartiles['75-й квартиль']}
            Асимметрия: {self.skewness()}
            Эксцесс: {self.kurt()}
            """


if __name__ == '__main__':
    # Читаем данные из CSV
    file_path = '../..'
    df = pd.read_csv(file_path)

    for column_name in df.columns:
        data = pd.to_numeric(df[column_name], errors='coerce').dropna().tolist()
        col = Column(column_name, data)
        print(col.summary())
