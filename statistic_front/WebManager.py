
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import scipy.stats as stats
import panel as pn

import statistic_beckend.corelition as cor
from statistic_beckend.StatColumn import Column
from statistic_beckend.StatTable import StringTable
import statistic_beckend.regress as reg
from statistic_beckend.t_student import get_crit_t


class TableManager:
    def __init__(self, df: pd.DataFrame):
        self.df = df.select_dtypes(include=[np.number])  # Оставляем только числовые данные

        self.columns = {col: Column(col, self.df[col].dropna().tolist()) for col in self.df.columns}

    def get_num_table(self):
        return [col.data for col in self.columns.values()]

    @property
    def table(self):
        return StringTable(self.df)

    @table.setter
    def table(self, new_table: list[Column]):
        if new_table is None:
            raise ValueError("Попытка присвоить НИЧЕГО")

        if not isinstance(new_table, list) or not all(isinstance(col, Column) for col in new_table):
            raise TypeError("Ожидается список объектов Column")

        self.df = pd.DataFrame({col.name: col.data for col in new_table})
        self.columns = {col.name: col for col in new_table}

    def get_table(self):
        return self.table

    def limit_rows(self, n: int):
        """Ограничивает количество строк в таблице до n"""
        limited_df = self.df.head(n)
        self.df = limited_df
        self.columns = {col: Column(col, limited_df[col].dropna().tolist()) for col in limited_df.columns}

    def get_idx(self, name_column):
        return list(self.columns).index(name_column)

    def normalize_the_table(self):
        try:
            for column in self.columns.values():
                column.normalize()

        except Exception as ex:
            print(f"Ошибка при нормализации\n{ex}")
            return False

        finally:
            print("Нормализация завершена")
            self.df = pd.DataFrame({col.name: col.data for col in self.columns.values()})

    def transform_box_cox(self):
        error_column = []
        try:
            for column in self.columns.values():
                flag = column.transformation()
                if not flag:
                    error_column.append(column.name)
        except Exception as ex:
            print(f"Ошибка при преобразовании\n{ex}")
            return False

        finally:
            print("Преобразование завершено")

            if error_column:
                print(f"Преобразованние не было совершено со столбцами:\n{error_column}")

            self.df = pd.DataFrame({col.name: col.data for col in self.columns.values()})

    def get_info_column(self, column_name:str) -> str:
        """
        Выдает текстовую информацию о столбце
        вычисленные значения и данные о разделении на интревалы
        """
        interval_info = self.columns[column_name].get_info_interval_stat()

        criteries_info = ''.join([
            f"\n{key}: {value}"for key, value in Column.check_normal
                (
            self.columns[column_name].data,
            interval_info["Интервал"],
            interval_info["Количество"],
            len(self.columns[column_name].data)
            ).items()
        ])

        return f"""
Точечный анализ выборки
        
    {self.columns[column_name].summary()}
____________________________________________________________________
    Интервальная статистика
        {
        StringTable(pd.DataFrame(interval_info))
        }
____________________________________________________________________
    Данные о нормальности выборки
        {criteries_info}
        """

    def plot_histogram(self, column_name: str):
        """
        Строит гистограмму выбранного столбца
        """
        data = self.columns[column_name].data
        fig, ax = plt.subplots()
        ax.hist(data, bins='auto', edgecolor='black', alpha=0.7)
        ax.set_title(f'Гистограмма: {column_name}')
        ax.set_xlabel(column_name)
        ax.set_ylabel('Частота')
        return fig

    def plot_empirical_function(self, column_name: str):
        """
        Строит график эмпирической функции распределения (ECDF)
        """
        data = np.sort(self.columns[column_name].data)
        y = np.arange(1, len(data) + 1) / len(data)

        fig, ax = plt.subplots()
        ax.step(data, y, where="post")
        ax.set_title(f'Эмпирическая функция: {column_name}')
        ax.set_xlabel(column_name)
        ax.set_ylabel('F(x)')
        return fig

    def plot_qq(self, column_name: str):
        """
        Строит Q-Q график для выбранного столбца
        """
        data = self.columns[column_name].data

        fig, ax = plt.subplots()
        stats.probplot(data, dist="norm", plot=ax)
        ax.set_title(f'Q-Q график: {column_name}')
        return fig

    @staticmethod
    def save_figure(fig, path: str):
        """
        Сохраняет переданный matplotlib Figure по указанному пути
        """
        try:
            fig.savefig(path, bbox_inches='tight')
            print(f"График сохранён в {path}")
        except Exception as e:
            print(f"Ошибка при сохранении графика: {e}")

    @staticmethod
    def to_panel(fig):
        """Возвращает панельный объект для визуализации matplotlib графика"""
        return pn.pane.Matplotlib(fig, tight=True)

    @staticmethod
    def get_my_t_crit(k):
        print(f"t = {get_crit_t(k, 0.05)}")
        return get_crit_t(k, 0.05)

    @staticmethod
    def get_bool_list(init_list, t):
        return [abs(value) >= t if value != '-' else '-' for value in init_list]

    def get_bool_matrix(self, matrix_t, k):
        t = self.get_my_t_crit(k)
        print(f"эталон студента {t} для {k}")
        return [
            self.get_bool_list(row, t)
            for row in matrix_t
        ]


    def corel_info(self, idx):
        num_table = self.get_num_table()
        count_rows = len(num_table[0])
        count_cols = len(self.columns)
        corr_matrix = np.corrcoef(num_table)

        R = cor.get_multiple_correlation_coefficient(corr_matrix, index=idx)

        t_table_paried_corelation = cor.get_t_table(count_rows-2, corr_matrix)

        bool_table_paried_corelation = self.get_bool_matrix(t_table_paried_corelation, k=count_rows-2)

        F_observed = cor.get_F(num_table, index=idx)

        try:
            r_relative = [
                [cor.get_r_12_(corr_matrix, i=index, j=j) if j != index else '-' for j in range(count_cols) ]
                for index in range(count_cols)
            ]
        except Exception as ex:
            print(ex)

        t_table_relative = [
            cor.get_t_list(list_r, l=count_cols - 2, n=count_rows)
            for list_r in r_relative
        ]

        bool_table_relative = self.get_bool_matrix(t_table_relative, count_rows-2-count_cols - 2)

        return {
            "Матрица корреляции парных коэффициентов":
                StringTable.create_any_table(
                    data=corr_matrix,
                    name_rows=self.columns.keys(),
                    name_columns=self.columns.keys()
                ),
            "Матрица значимости парных коэффициентов":
                StringTable.create_any_table(
                    data=t_table_paried_corelation,
                    name_rows=self.columns.keys(),
                    name_columns=self.columns.keys()
                ),
            "Матрица значимости (True/False) парных коэффициентов":
                StringTable.create_any_table(
                data=bool_table_paried_corelation,
                name_rows=self.columns.keys(),
                name_columns=self.columns.keys()
            ),
            "Коэффициент множественной корреляции": R,
            "Значение критерия Фишера для КМК": F_observed,

            "Матрица корреляции частных коэффициентов":
                StringTable.create_any_table(
                    data=r_relative,
                    name_rows=self.columns.keys(),
                    name_columns=self.columns.keys()
                ),
            "Матрица значимости частных коэффициентов":
                StringTable.create_any_table(
                    data=t_table_relative,
                    name_rows=self.columns.keys(),
                    name_columns=self.columns.keys()
                ),
            "Матрица значимости (True/False) частных коэффициентов":
                StringTable.create_any_table(
                data=bool_table_relative,
                name_rows=self.columns.keys(),
                name_columns=self.columns.keys()
            )
        }

    def get_regression_coefficients(self, idx: int):
        num_table = self.get_num_table()
        return reg.linear_regression_coefficients(num_table, y_index=idx)

    def regress_info(self, idx: int):
        num_table = self.get_num_table()
        count_cols = len(num_table)
        koef = self.get_regression_coefficients(idx)
        student = reg.t_statistics(num_table, y_index=idx)
        table = [*zip(koef, student, )]

        column_student_bool = self.get_bool_list(student, self.get_my_t_crit(len(num_table[0]) - count_cols - 1))

        F = cor.get_F(num_table, index=idx)
        F_crit = reg.get_fisher_value(count_cols - 1, len(num_table[0]) - count_cols)

        mae = reg.mean_absolute_error(num_table, y_index=idx, coefficients=koef)

        equation = reg.regression_equation_string(koef)

        return {
            "Таблица коэффициентов уравнения регрессии и критерия Стьюдента":
                StringTable.create_any_table(
                    data=table,
                    name_rows=['a'] + [f"b{i}" for i in range(count_cols-1)],
                    name_columns=['Коэффициенты уравнения', "Значения Cтьюдента"]
                ),
            "Колонна значимости коэффициента стьюдента":
                StringTable.create_any_table(
                    data=column_student_bool,
                    name_rows=['a'] + [f"b{i}" for i in range(count_cols - 1)],
                    name_columns=["Значения Cтьюдента"]
                ),
            "Уравнение регрессии": equation,
            "MAE":mae,
            "Таблица для критериев":
            StringTable.create_any_table(
                data=[
                    cor.get_multiple_correlation_coefficient(np.corrcoef(num_table), index=idx) ** 2,
                    F,
                    F_crit,
                    abs(F) >= F_crit
                ],
                name_rows=[
                    "Коэффициент детерминации",
                    "Критерий Фишера",
                    "Эталонное значение критерия Фишера",
                    "Модель регрессии значима"
                ],
                name_columns=["Значения"]
            ),
            "Таблица прогнозов модели":
            StringTable(reg.predict_values(self.get_num_table(), idx, koef))

        }

    @staticmethod
    def get_dict_info_str(info_dict):
        info = []
        for key, value in info_dict.items():
            try:
                info.append(f"{key}\n{value}")
            except:
                print(f"Не удалось добавить: {key}")

        return '\n'.join(info)


if __name__ == '__main__':

    print("start")
    file_name = '../last_WineQT.csv'

    manager = TableManager(pd.read_csv(file_name))

    manager.transform_box_cox()

    manager.normalize_the_table()

    tmp = manager.get_dict_info_str(manager.regress_info(11))

    print(tmp)


