import numpy as np
import warnings
import traceback


warnings.simplefilter("always")

def log_warning_context(message, matrix=None, i=None, j=None):
    print("⚠️ Предупреждение:")
    print(message)
    if i is not None and j is not None:
        print(f"  -> Индексы: i={i}, j={j}")
    if matrix is not None:
        print(f"  -> Значения: {matrix}")
    print("-" * 50)



def get_multiple_correlation_coefficient(corr_matrix, index=11) -> float:
    try:
        D = np.linalg.det(corr_matrix)
        sub_matrix = np.delete(corr_matrix, index, axis=0)
        sub_matrix = np.delete(sub_matrix, index, axis=1)
        Dii = np.linalg.det(sub_matrix)

        result = np.sqrt(1 - (D / Dii))
        if np.isnan(result):
            log_warning_context("NaN в результате get_multiple_correlation_coefficient", corr_matrix, index)
        return result
    except Exception as e:
        log_warning_context(f"Ошибка в get_multiple_correlation_coefficient: {e}", corr_matrix, index)
        traceback.print_exc()


def get_list_kmk(matrix, count_cols):
    corr_matrix = np.corrcoef(matrix)
    return [get_multiple_correlation_coefficient(corr_matrix, index) for index in range(count_cols)]

def get_t_table(k, corr_matrix):
    """
    для частных r12
    :param k: - число степеней свободы
    :param corr_matrix:
    :return:
    """
    return [[r * np.sqrt(k) / (1 - r**2) if i != j else '-' for j, r in enumerate(row)] for i, row in enumerate(corr_matrix)]

def get_F(matrix, index=11) -> float:
    """
    Данный параметр сравнивают с критическим, которое определяется с помощью
    альфа - уровень значимости
    m1 = k
    m2 = n - k - 1
    где m - число степеней свободы

    :param matrix:
    :param index:
    :return:
    """
    n = len(matrix[0])
    k = len(matrix)
    R = get_multiple_correlation_coefficient(np.corrcoef(matrix), index)
    return (n-k-1) * R**2 / (k * (1 - R**2))


def get_r_12_(corr_matrix, i=0, j=1):
    try:
        sub_matrix = np.delete(corr_matrix, i, axis=0)
        sub_matrix = np.delete(sub_matrix, j, axis=1)
        D12 = np.linalg.det(sub_matrix)

        sub_matrix = np.delete(corr_matrix, i, axis=0)
        sub_matrix = np.delete(sub_matrix, i, axis=1)
        D11 = np.linalg.det(sub_matrix)

        sub_matrix = np.delete(corr_matrix, j, axis=0)
        sub_matrix = np.delete(sub_matrix, j, axis=1)
        D22 = np.linalg.det(sub_matrix)

        result = - D12 / np.sqrt(D11 * D22)
        if np.isnan(result):
            log_warning_context("NaN в результате get_r_12_", corr_matrix, i, j)
        return result
    except Exception as e:
        log_warning_context(f"Ошибка в get_r_12_: {e}", corr_matrix, i, j)
        traceback.print_exc()


def get_t_list(r_relative, l, n):
    t_list = []
    for r in r_relative:
        if r == '-':
            t_list.append('-')
            continue
        try:
            t_val = r * np.sqrt(n - 2 - l) / np.sqrt(1 - r ** 2)
            if np.isnan(t_val):
                log_warning_context(f"NaN в get_t_list для r = {r}", r_relative)
            t_list.append(t_val)
        except Exception as e:
            log_warning_context(f"Ошибка в get_t_list: {e}", r_relative)
            t_list.append('NaN')
    return t_list