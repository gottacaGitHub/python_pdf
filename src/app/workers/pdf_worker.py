"""
Worker для обработки PDF в фоне
"""
import traceback
from pathlib import Path

from PyQt5.QtCore import QObject, QRunnable, pyqtSignal, pyqtSlot

from ..core.pdf import PDF
from ..helpers.validators import PDFValidator


class WorkerSignals(QObject):
    """Сигналы worker"""
    started = pyqtSignal()
    progress = pyqtSignal(int, int, bool, str)
    finished = pyqtSignal(int, int, list)
    error = pyqtSignal(str)
    validation_result = pyqtSignal(bool, str)


class PDFWorker(QRunnable):
    """Worker для обработки PDF"""

    def __init__(self, input_path: Path, output_dir: Path, search_word: str = "тест"):
        super().__init__()
        self.input_path = input_path
        self.output_dir = output_dir
        self.search_word = search_word
        self.signals = WorkerSignals()
        self._stop_requested = False
        self._is_running = False

    @pyqtSlot()
    def run(self):
        try:
            self._is_running = True
            self.signals.started.emit()

            is_valid, message = PDFValidator.validate_file(self.input_path)
            self.signals.validation_result.emit(is_valid, message)

            if not is_valid:
                self.signals.error.emit(f"Ошибка валидации: {message}")
                return

            pdf = PDF()
            result_gen = pdf.exec_pages(
                self.input_path,
                self.output_dir,
                self.search_word
            )

            total_pages = 0
            found_count = 0
            errors = []

            for current, total, found, error in result_gen:
                if self._stop_requested:
                    break
                total_pages = total
                if found:
                    found_count += 1
                if error:
                    errors.append(error)
                self.signals.progress.emit(current, total, found, error)

            self.signals.finished.emit(total_pages, found_count, errors)

        except Exception as e:
            error_msg = f"{str(e)}\n{traceback.format_exc()}"
            self.signals.error.emit(error_msg)
        finally:
            self._is_running = False

    def stop(self):
        if self._is_running:
            self._stop_requested = True