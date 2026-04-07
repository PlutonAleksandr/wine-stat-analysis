import panel as pn
import pandas as pd
import io

from statistic_beckend.StatTable import StringTable
from statistic_front.Artist import Artist
from statistic_front.WebManager import TableManager

pn.extension('plotly', 'tabulator')


class PanelInterface:
    def __init__(self):
        self.manager = None

        self.file_input = pn.widgets.FileInput(accept='.csv', name="📁 Загрузить CSV")
        self.column_selector = pn.widgets.Select(name="📌 Выбор столбца", options=[])
        self.limit_input = pn.widgets.IntInput(name="🔢 Оставить N строк", value=10, step=1, start=1)
        self.btn_limit = pn.widgets.Button(name="✂️ Применить", button_type="warning")

        self.btn_normalize = pn.widgets.Button(name="🔃 Нормализовать", button_type="primary")
        self.btn_boxcox = pn.widgets.Button(name="🔀 Box-Cox", button_type="primary")
        self.btn_info = pn.widgets.Button(name="ℹ️ Вычислить информацию о столбце", button_type="default")
        self.plot_type = pn.widgets.RadioButtonGroup(
            name="Графики", options=["Гистограмма", "Эмпирическая функция", "Q-Q график"],
            button_type='success', orientation='horizontal'
        )

        self.btn_correlation = pn.widgets.Button(name="📊 Корреляция", button_type="success")
        self.btn_regression = pn.widgets.Button(name="📉 Регрессия", button_type="primary")

        self.df_pane = pn.pane.DataFrame(sizing_mode='stretch_width')
        self.info_pane = pn.pane.Str("ℹ️ Загрузите CSV", sizing_mode='stretch_width')
        self.plot_pane = pn.pane.Matplotlib(sizing_mode='stretch_width')

        self.corr_result = pn.Column()
        self.reg_result = pn.Column()

        # События
        self.file_input.param.watch(self.load_file, 'value')
        self.btn_limit.on_click(self.limit_table_rows)
        self.btn_normalize.on_click(self.normalize_table)
        self.btn_boxcox.on_click(self.transform_boxcox)
        self.btn_info.on_click(self.display_info)
        self.plot_type.param.watch(self.display_plot, 'value')
        self.btn_correlation.on_click(self.perform_correlation_analysis)
        self.btn_regression.on_click(self.perform_regression_analysis)

    def load_file(self, event):
        try:
            # Прочитать данные из байтового потока
            file_bytes = event.new
            if not file_bytes:
                self.info_pane.object = "⚠️ Файл не выбран."
                return

            df = pd.read_csv(io.BytesIO(file_bytes),
                             encoding='utf-8')  # при необходимости можно попробовать другие кодировки

            # Заново создать менеджер
            self.manager = TableManager(df)

            # Обновить интерфейс
            self.df_pane.object = self.manager.df
            self.column_selector.options = list(self.manager.columns.keys())
            self.column_selector.value = None

            self.info_pane.object = "✅ Файл успешно загружен. Выберите столбец."
            self.plot_pane.object = None
            self.corr_result.clear()
            self.reg_result.clear()

            # Очистка виджета, чтобы можно было загрузить тот же файл заново
            self.file_input.value = None

        except Exception as e:
            self.info_pane.object = f"❌ Ошибка при загрузке: {e}"

    def limit_table_rows(self, _):
        if self.manager:
            try:
                n = self.limit_input.value
                self.manager.limit_rows(n)
                self.df_pane.object = self.manager.df
                self.column_selector.options = list(self.manager.columns.keys())
                self.info_pane.object = f"✅ Таблица ограничена до {n} строк."
            except Exception as e:
                self.info_pane.object = f"❌ Ошибка при ограничении: {e}"

    def normalize_table(self, _):
        if self.manager:
            self.manager.normalize_the_table()
            self.df_pane.object = self.manager.df
            self.info_pane.object = "✅ Таблица нормализована."

    def transform_boxcox(self, _):
        if self.manager:
            self.manager.transform_box_cox()
            self.df_pane.object = self.manager.df
            self.info_pane.object = "✅ Box-Cox выполнен."

    def display_info(self, _):
        if self.manager and self.column_selector.value:
            info = self.manager.get_info_column(self.column_selector.value)
            self.info_pane.object = f"\n{info}\n"

    def display_plot(self, event):
        if self.manager and self.column_selector.value:
            col = self.column_selector.value
            plot_map = {
                "Гистограмма": self.manager.plot_histogram,
                "Эмпирическая функция": self.manager.plot_empirical_function,
                "Q-Q график": self.manager.plot_qq
            }
            fig = plot_map[event.new](col)
            self.plot_pane.object = fig

    def append_info(self, item_window, key, val):
        item_window.append(pn.pane.Markdown(f"### {key}"))

        if isinstance(val, StringTable):
            item_window.append(pn.pane.DataFrame(val.df))
        elif isinstance(val, pd.DataFrame):
            item_window.append(pn.pane.DataFrame(val))
        elif isinstance(val, pd.io.formats.style.Styler):
            item_window.append(pn.pane.HTML(val.to_html(), sizing_mode='stretch_width'))
        elif isinstance(val, pn.pane.PaneBase):
            item_window.append(val)
        else:
            item_window.append(pn.pane.Markdown(str(val)))

    def apply_highlight(self, value_df: pd.DataFrame, bool_df: pd.DataFrame):
        return value_df.style.apply(
            lambda _: Artist.highlight_by_logic(bool_df),
            axis=None
        )

    def perform_correlation_analysis(self, _):
        if self.manager and self.column_selector.value:
            try:
                info = self.manager.corel_info(idx=self.manager.get_idx(self.column_selector.value))
                self.corr_result.clear()

                self.append_info(self.corr_result, "Матрица корреляции парных коэффициентов", info["Матрица корреляции парных коэффициентов"])
                self.append_info(self.corr_result, "Матрица значимости парных коэффициентов",
                                 self.apply_highlight(info["Матрица значимости парных коэффициентов"].df,
                                                      info["Матрица значимости (True/False) парных коэффициентов"].df))
                self.append_info(self.corr_result, "Коэффициент множественной корреляции", info["Коэффициент множественной корреляции"])
                self.append_info(self.corr_result, "Значение критерия Фишера для КМК", info["Значение критерия Фишера для КМК"])
                self.append_info(self.corr_result, "Матрица корреляции частных коэффициентов", info["Матрица корреляции частных коэффициентов"])
                self.append_info(self.corr_result, "Матрица значимости частных коэффициентов",
                                 self.apply_highlight(info["Матрица значимости частных коэффициентов"].df,
                                                      info["Матрица значимости (True/False) частных коэффициентов"].df))
            except Exception as e:
                self.corr_result.objects = [pn.pane.Markdown(f"❌ Ошибка: {e}")]

    def perform_regression_analysis(self, _):
        if not self.manager or not self.column_selector.value:
            return

        try:
            info = self.manager.regress_info(idx=self.manager.get_idx(self.column_selector.value))
            idx_column = self.manager.get_idx(self.column_selector.value)
            regression_coeffs = self.manager.get_regression_coefficients(
                idx=idx_column
            )
            self.reg_result.clear()

            self.append_info(self.reg_result, "Таблица коэффициентов уравнения регрессии и критерия Стьюдента",
                             Artist.highlight_using_a_mask(
                                 info["Таблица коэффициентов уравнения регрессии и критерия Стьюдента"].df,
                                 info["Колонна значимости коэффициента стьюдента"].df,
                                 "Значения Cтьюдента"
                             ))
            self.append_info(self.reg_result, "Уравнение регрессии", info["Уравнение регрессии"])
            self.append_info(self.reg_result, "MAE", info["MAE"])
            self.append_info(self.reg_result, "Таблица для критериев", info["Таблица для критериев"])

            # Ввод значений
            input_fields = []
            input_column = pn.Column()
            for i in range(1, len(regression_coeffs)):
                field = pn.widgets.FloatInput(name=f"X{i}", value=0.0)
                input_fields.append(field)
                input_column.append(field)

            predict_button = pn.widgets.Button(name="📌 Предсказать по модели", button_type="success")
            predict_result = pn.pane.Markdown("", sizing_mode="stretch_width")

            def _predict(_):
                try:
                    x_vals = [field.value for field in input_fields]
                    x_vals = [
                        self.manager.columns[column_name].normalize_x(x)
                        for idx, (x, column_name) in enumerate(zip(x_vals, self.manager.columns.keys()))
                        if idx != idx_column
                    ]
                    a0 = regression_coeffs[0]
                    result = a0 + sum(b * x for b, x in zip(regression_coeffs[1:], x_vals))
                    predict_result.object = f"### 📍 Предсказанное значение Y: **{result:.4f}**"
                except Exception as e:
                    predict_result.object = f"❌ Ошибка при предсказании: {e}"

            predict_button.on_click(_predict)

            self.reg_result.append(pn.pane.Markdown("### 🔢 Ввод значений признаков для предсказания:"))
            self.reg_result.append(input_column)
            self.reg_result.append(predict_button)
            self.reg_result.append(predict_result)

            self.append_info(self.reg_result, "Таблица прогнозов модели", info["Таблица прогнозов модели"])

        except Exception as e:
            self.reg_result.objects = [pn.pane.Markdown(f"❌ Ошибка: {e}")]

    def view(self):
        return pn.Column(
            "# 📊 Интерфейс анализа CSV",
            self.file_input,
            pn.Row(self.btn_normalize, self.btn_boxcox),
            pn.Row(self.column_selector, self.btn_info),
            pn.Row(self.limit_input, self.btn_limit),
            pn.Tabs(
                ("📋 Таблица", self.df_pane),
                ("ℹ️ Информация", self.info_pane),
                ("📈 Графики", pn.Column(self.plot_type, self.plot_pane)),
                ("📊 Корреляция", pn.Column(self.btn_correlation, self.corr_result)),
                ("📉 Регрессия", pn.Column(self.btn_regression, self.reg_result))
            ),
            sizing_mode='stretch_width'
        )


if __name__.startswith("bokeh"):
    interface = PanelInterface()
    interface.view().servable()
