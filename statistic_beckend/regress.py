import os
import numpy as np
import json

def find_closest_or_max(values, target):
    """Находит ближайшее большее значение или максимальное."""
    values = sorted(values)
    for v in values:
        if v >= target:
            return v
    return values[-1]


def get_fisher_value(v1_input, v2_input, fisher_path: str = None)->float:

    if fisher_path is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        fisher_path = os.path.join(base_dir, "fisher.json")

    with open(fisher_path, 'r', encoding='utf-8') as file:
        fisher_data = json.load(file)

    v1_list = fisher_data["v1"]

    chosen_v1 = find_closest_or_max(v1_list, v1_input)
    chosen_v2_key = str(find_closest_or_max(map(int, fisher_data["v2"].keys()), v2_input))

    index_in_v1 = v1_list.index(chosen_v1)

    v2_list = fisher_data["v2"][chosen_v2_key]
    if index_in_v1 >= len(v2_list):
        index_in_v1 = len(v2_list) - 1  # защита от выхода за границы

    value = v2_list[index_in_v1]

    print(f"Использовано v1={chosen_v1} (индекс {index_in_v1}), v2={chosen_v2_key}")
    return value


def linear_regression_coefficients(data, y_index):
    """
    data: list of lists [параметр][исследование]
    y_index: индекс параметра, который является Y
    return: array([a, b1, b2, ..., bk])
    """
    data = np.array(data, dtype=float)

    # Транспонируем: строки — наблюдения, столбцы — параметры
    data = data.T

    Y = data[:, y_index].reshape(-1, 1)
    X = np.delete(data, y_index, axis=1)

    # Добавляем столбец единиц для свободного члена
    ones = np.ones((X.shape[0], 1))
    X = np.hstack((ones, X))

    # Обычная формула МНК через обратную матрицу
    Xt = X.T
    XtX = Xt @ X

    try:
        XtX_inv = np.linalg.inv(XtX)
    except np.linalg.LinAlgError:
        raise ValueError("Матрица (X^T X) вырождена — невозможно обратить. "
                         "Попробуй использовать np.linalg.pinv.")

    b = XtX_inv @ Xt @ Y
    return b.flatten()


def mean_absolute_error(data, y_index, coefficients):
    """
    data: list of lists [параметр][исследование]
    y_index: индекс параметра, который является Y
    coefficients: array([a, b1, b2, ..., bk])
    return: средняя абсолютная ошибка
    """
    data = np.array(data, dtype=float)
    data = data.T

    Y = data[:, y_index]
    X = np.delete(data, y_index, axis=1)

    expected_length = X.shape[1] + 1
    if len(coefficients) != expected_length:
        raise ValueError(
            f"Ожидалось {expected_length} коэффициентов, а получено {len(coefficients)}"
        )

    ones = np.ones((X.shape[0], 1))
    X = np.hstack((ones, X))

    Y_hat = X @ coefficients
    mae = np.mean(np.abs(Y - Y_hat))
    return mae


def regression_equation_string(coefficients):
    """
    coefficients: array([a, b1, ..., bk])
    return: строка вида 'y = a + b1*x1 + b2*x2 + ...'
    """
    coeffs = np.array(coefficients).flatten()
    terms = [f"{coeffs[0]:.4f}"]

    for i, coeff in enumerate(coeffs[1:], start=0):
        sign = "+" if coeff >= 0 else "-"
        terms.append(f" {sign} {abs(coeff):.4f}*x{i}")

    return "y = " + "".join(terms)

def t_statistics(data, y_index):
    """
    data: [параметр][исследование]
    y_index: индекс целевого параметра
    return: список t-статистик для каждого коэффициента
    """
    data = np.array(data, dtype=float)
    data = data.T  # теперь строки — наблюдения

    Y = data[:, y_index].reshape(-1, 1)
    X = np.delete(data, y_index, axis=1)

    n = X.shape[0]
    k = X.shape[1]

    # Добавим столбец единиц
    ones = np.ones((n, 1))
    X = np.hstack((ones, X))

    # МНК
    Xt = X.T
    XtX_inv = np.linalg.inv(Xt @ X)
    b = XtX_inv @ Xt @ Y
    Y_hat = X @ b

    # Остатки и оценка дисперсии
    residuals = Y - Y_hat
    s_squared = (residuals.T @ residuals) / (n - k - 1)
    s_squared = s_squared.item()  # преобразуем в скаляр

    # Стандартные ошибки коэффициентов:
    se = np.sqrt(np.diag(s_squared * XtX_inv))

    # t-статистики:
    t_values = b.flatten() / se

    return t_values.tolist()

def predict_values(data, y_index, coefficients):
    """
    Делает прогноз значений Y и возвращает сравнение с фактом.
    Возвращает: DataFrame с колонками [Y_реальное, Y_прогноз, Ошибка]
    """
    import pandas as pd

    data = np.array(data, dtype=float).T
    Y_real = data[:, y_index]
    X = np.delete(data, y_index, axis=1)

    ones = np.ones((X.shape[0], 1))
    X = np.hstack((ones, X))

    Y_pred = X @ coefficients
    error = Y_real - Y_pred

    return pd.DataFrame({
        "Реальное значение": Y_real,
        "Рассчитанное значение": Y_pred,
        "Ошибка": error
    })
