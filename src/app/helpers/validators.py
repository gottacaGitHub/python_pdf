from pathlib import Path
from typing import Tuple
from pypdf import PdfReader


class PDFValidator:
    """Валидатор PDF файлов"""

    @staticmethod
    def validate_file(file_path: Path) -> Tuple[bool, str]:
        """Проверяет корректность PDF файла"""
        try:
            if not file_path.exists():
                return False, "Файл не существует"

            if file_path.suffix.lower() != '.pdf':
                return False, "Не PDF файл"

            if file_path.stat().st_size > 100 * 1024 * 1024:  # 100MB
                return False, "Файл слишком большой (макс. 100MB)"

            try:
                with open(file_path, 'rb') as f:
                    reader = PdfReader(f)
                    if len(reader.pages) == 0:
                        return False, "PDF не содержит страниц"
                    _ = reader.pages[0].extract_text()
            except Exception as e:
                return False, f"Некорректный PDF: {str(e)}"

            return True, "OK"

        except Exception as e:
            return False, f"Ошибка валидации: {str(e)}"