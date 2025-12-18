import re
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

SEARCH_WORD = "тест"
SEARCH_REGEX = re.compile(r'\bтест\b', re.IGNORECASE)

FILE_NAME_PATTERN = "{name}_page_{page:03d}.pdf"

WINDOW_TITLE = "PDF"
WINDOW_SIZE = (600, 300)

MAX_FILE_SIZE = 100 * 1024 * 1024

MESSAGES = {
    'no_file': 'Выберите PDF файл',
    'no_folder': 'Выберите папку для сохранения',
    'processing': 'Обработка...',
    'complete': 'Готово',
    'error': 'Ошибка',
    'no_pages': 'Страницы со словом "тест" не найдены',
    'invalid_pdf': 'Некорректный PDF файл',
    'file_too_large': 'Файл слишком большой (макс. 100MB)',
}