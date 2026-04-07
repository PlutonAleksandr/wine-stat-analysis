import math
from scipy.special import erf

from statistic_beckend.StatInterval import Interval


def fi(border: float, arithmetic_mean: float, standard_deviation: float) -> float:
    """Функция Лапласса с использованием функции ошибок (erf)"""
    z = (border - arithmetic_mean) / standard_deviation
    return 0.5 * (1 + erf(z / math.sqrt(2)))


def Pi(interval: Interval, arithmetic_mean: float, standard_deviation: float) -> float:
    return fi(interval.right, arithmetic_mean, standard_deviation) - fi(interval.left, arithmetic_mean,
                                                                        standard_deviation)

def ksi(intervals: list[Interval], arithmetic_mean: float, standard_deviation: float, frequencies: list[int],
        sample_size: int) -> float:
    """Поиск значения Пирсона для столбца"""
    Ei = [sample_size * Pi(interval, arithmetic_mean, standard_deviation) for interval in intervals]

    sum_expected = sum(Ei)

    if sum_expected != 0:
        Ei = [freq * (sample_size / sum_expected) for freq in Ei]

    return sum([(n_i - e_i) ** 2 / e_i for n_i, e_i in zip(frequencies, Ei) if e_i > 0])