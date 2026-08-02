from pathlib import Path

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'data'
REPORTS_DIR = BASE_DIR / 'reports'
LOGS_DIR = BASE_DIR / 'logs'

for dir_path in [DATA_DIR, REPORTS_DIR, LOGS_DIR]:
    dir_path.mkdir(exist_ok=True)

STATUS_COLUMN = 'status'
DELIVERED_STATUS = 'Delivered'
REPORT_FILENAME = REPORTS_DIR / 'aggregated_results.csv'
LOG_FILENAME = LOGS_DIR / 'errors.log'
