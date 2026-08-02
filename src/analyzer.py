import pandas as pd
import logging
from pathlib import Path
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
import config

class OrderAnalyzer:
    def __init__(self):
        self.logger = self._setup_logger()
        self.results = []

    def _setup_logger(self):
        logger = logging.getLogger('OrderAnalyzer')
        logger.setLevel(logging.ERROR)
        fh = logging.FileHandler(config.LOG_FILENAME, encoding='utf-8')
        fh.setLevel(logging.ERROR)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        fh.setFormatter(formatter)
        logger.addHandler(fh)
        return logger

    def load_file(self, filepath):
        try:
            df = pd.read_csv(filepath)
            if df.empty:
                raise ValueError("Файл пуст")
            return df
        except Exception as e:
            self.logger.error(f"Ошибка загрузки {filepath}: {str(e)}")
            return None

    def filter_delivered(self, df):
        if config.STATUS_COLUMN in df.columns:
            return df[df[config.STATUS_COLUMN] == config.DELIVERED_STATUS]
        return df

    def calculate_metrics(self, df, filename):
        metrics = {
            'filename': filename,
            'total_orders': len(df),
            'delivered_orders': len(self.filter_delivered(df)),
            'unique_customers': df['person_id'].nunique(),
            'total_revenue': df['total_amount'].sum(),
            'avg_order_value': df['total_amount'].mean(),
            'max_order': df['total_amount'].max(),
            'min_order': df['total_amount'].min(),
        }
        if config.STATUS_COLUMN in df.columns:
            status_counts = df[config.STATUS_COLUMN].value_counts()
            for status in df[config.STATUS_COLUMN].unique():
                metrics[f'status_{status}'] = status_counts.get(status, 0)
        if 'currency' in df.columns:
            currency_counts = df['currency'].value_counts()
            for currency in df['currency'].unique():
                metrics[f'currency_{currency}'] = currency_counts.get(currency, 0)
        return metrics

    def process_file(self, filepath):
        filename = Path(filepath).name
        print(f"Обработка: {filename}")
        df = self.load_file(filepath)
        if df is None:
            return None
        try:
            metrics = self.calculate_metrics(df, filename)
            return metrics
        except Exception as e:
            self.logger.error(f"Ошибка расчёта метрик в {filename}: {str(e)}")
            return None

    def process_all(self):
        csv_files = list(config.DATA_DIR.glob('*.csv'))
        if not csv_files:
            print("CSV-файлы не найдены в папке data/")
            return
        print(f"Найдено файлов: {len(csv_files)}")
        for filepath in csv_files:
            result = self.process_file(filepath)
            if result:
                self.results.append(result)
        print(f"Успешно обработано: {len(self.results)} файлов")

    def save_report(self):
        if not self.results:
            print("Нет данных для отчёта")
            return
        df_results = pd.DataFrame(self.results)
        df_results.to_csv(config.REPORT_FILENAME, index=False)
        print(f"Отчёт сохранён: {config.REPORT_FILENAME}")
        print("\nОбщая сводка:")
        print(f"Всего заказов: {df_results['total_orders'].sum():,}")
        print(f"Уникальных покупателей: {df_results['unique_customers'].sum():,}")
        print(f"Общая выручка: ${df_results['total_revenue'].sum():,.2f}")

    def run(self):
        print("Запуск анализа заказов...")
        self.process_all()
        self.save_report()


    
