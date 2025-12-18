import logging
from pathlib import Path
from typing import Generator, Any

from pypdf import PdfReader, PdfWriter

from .search import SearchContext
from ..helpers.constants import FILE_NAME_PATTERN


class PDF:
    """Обработчик PDF файлов"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.search_context = SearchContext()

    def exec_pages(
            self,
            input_path: Path,
            output_dir: Path,
            search_word: str
    ) -> Generator[tuple[int, int, bool, str], None, tuple[int, int, list[Any]]]:
        """
        Обрабатывает PDF
        Yields:
            (current_page, total_pages, found, error_message)
        Returns:
            (total_pages, found_count, error_messages)
        """
        total_pages = 0
        found_count = 0
        errors = []

        try:
            with open(input_path, 'rb') as file:
                reader = PdfReader(file)
                total_pages = len(reader.pages)

                for page_num in range(total_pages):
                    page = reader.pages[page_num]
                    found = False
                    error_msg = ""

                    try:
                        text = page.extract_text() or ""

                        if self.search_context.execute_search(text, search_word):
                            output_name = FILE_NAME_PATTERN.format(
                                name=input_path.stem,
                                page=page_num + 1
                            )
                            output_path = output_dir / output_name
                            writer = PdfWriter()
                            writer.add_page(page)
                            with open(output_path, 'wb') as out_file:
                                writer.write(out_file)

                            found = True
                            found_count += 1

                    except Exception as e:
                        error_msg = f"Страница {page_num + 1}: {str(e)}"
                        errors.append(error_msg)
                        self.logger.error(error_msg)

                    yield page_num + 1, total_pages, found, error_msg

        except Exception as e:
            error_msg = f"Ошибка обработки файла: {str(e)}"
            errors.append(error_msg)
            self.logger.error(error_msg)

        return total_pages, found_count, errors