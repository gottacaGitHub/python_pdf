from pathlib import Path

from PyQt5.QtCore import QThreadPool, pyqtSlot
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QFileDialog,
    QProgressBar, QMessageBox, QStatusBar
)

from ..helpers.constants import MESSAGES, WINDOW_TITLE, WINDOW_SIZE
from ..workers.pdf_worker import PDFWorker


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.status_bar = None
        self.progress = None
        self.process_btn = None
        self.folder_btn = None
        self.folder_path = None
        self.folder_label = None
        self.file_btn = None
        self.file_path = None
        self.file_label = None
        self.input_file = None
        self.output_dir = None
        self.thread_pool = QThreadPool()

        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle(WINDOW_TITLE)
        self.setFixedSize(*WINDOW_SIZE)

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setSpacing(10)

        file_layout = QHBoxLayout()
        self.file_label = QLabel("Файл:")
        self.file_path = QLineEdit()
        self.file_path.setReadOnly(True)
        self.file_btn = QPushButton("Выбрать PDF")
        self.file_btn.clicked.connect(self.select_file)

        file_layout.addWidget(self.file_label)
        file_layout.addWidget(self.file_path)
        file_layout.addWidget(self.file_btn)
        layout.addLayout(file_layout)

        folder_layout = QHBoxLayout()
        self.folder_label = QLabel("Папка:")
        self.folder_path = QLineEdit()
        self.folder_path.setReadOnly(True)
        self.folder_btn = QPushButton("Выбрать папку")
        self.folder_btn.clicked.connect(self.select_folder)

        folder_layout.addWidget(self.folder_label)
        folder_layout.addWidget(self.folder_path)
        folder_layout.addWidget(self.folder_btn)
        layout.addLayout(folder_layout)

        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        self.process_btn = QPushButton("Начать обработку")
        self.process_btn.clicked.connect(self.start_processing)
        self.process_btn.setEnabled(False)
        layout.addWidget(self.process_btn)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Выберите файл и папку")

        layout.addStretch()

    def select_file(self):
        """Выбор PDF файла"""
        file_name, _ = QFileDialog.getOpenFileName(
            self, "Выберите PDF", "", "PDF Files (*.pdf)"
        )

        if file_name:
            self.input_file = Path(file_name)
            self.file_path.setText(file_name)
            self.check_ready()

    def select_folder(self):
        """Выбор папки"""
        folder_name = QFileDialog.getExistingDirectory(self, "Выберите папку")

        if folder_name:
            self.output_dir = Path(folder_name)
            self.folder_path.setText(folder_name)
            self.check_ready()

    def check_ready(self):
        """Проверка готовности к обработке"""
        if self.input_file and self.output_dir:
            self.process_btn.setEnabled(True)
            self.status_bar.showMessage("Готово к обработке")
        else:
            self.process_btn.setEnabled(False)

            if not self.input_file:
                self.status_bar.showMessage(MESSAGES['no_file'])
            elif not self.output_dir:
                self.status_bar.showMessage(MESSAGES['no_folder'])

    def start_processing(self):
        """Запуск обработки"""
        if not self.input_file:
            QMessageBox.warning(self, "Ошибка", MESSAGES['no_file'])
            return

        if not self.output_dir:
            QMessageBox.warning(self, "Ошибка", MESSAGES['no_folder'])
            return

        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.set_ui_enabled(False)
        self.progress.setVisible(True)
        self.status_bar.showMessage(MESSAGES['processing'])

        worker = PDFWorker(self.input_file, self.output_dir)
        worker.signals.started.connect(self.on_started)
        worker.signals.progress.connect(self.on_progress)
        worker.signals.finished.connect(self.on_finished)
        worker.signals.error.connect(self.on_error)
        worker.signals.validation_result.connect(self.on_validation)

        self.thread_pool.start(worker)

    def set_ui_enabled(self, enabled: bool):
        """Включение/отключение UI"""
        self.file_btn.setEnabled(enabled)
        self.folder_btn.setEnabled(enabled)
        self.process_btn.setEnabled(enabled)

    @pyqtSlot()
    def on_started(self):
        """Обработчик начала обработки"""
        self.status_bar.showMessage("Начата обработка...")

    @pyqtSlot(int, int, bool, str)
    def on_progress(self, current: int, total: int, found: bool, error: str):
        """Обновление прогресса"""
        self.progress.setMaximum(total)
        self.progress.setValue(current)

        status = f"Обработано: {current}/{total}"
        if found:
            status += " (найдено)"
        if error:
            status += f" - {error}"

        self.status_bar.showMessage(status)

    @pyqtSlot(int, int, list)
    def on_finished(self, total: int, found: int, errors: list):
        """Обработчик завершения"""
        self.set_ui_enabled(True)
        self.progress.setVisible(False)

        if found == 0:
            QMessageBox.information(self, "Результат", MESSAGES['no_pages'])
        else:
            msg = f"Обработано страниц: {total}\nНайдено страниц: {found}"
            if errors:
                msg += f"\nОшибок: {len(errors)}"
            QMessageBox.information(self, "Готово", msg)

        self.status_bar.showMessage(MESSAGES['complete'])

    @pyqtSlot(str)
    def on_error(self, error: str):
        """Обработчик ошибки"""
        self.set_ui_enabled(True)
        self.progress.setVisible(False)
        QMessageBox.critical(self, "Ошибка", error)
        self.status_bar.showMessage("Ошибка")

    @pyqtSlot(bool, str)
    def on_validation(self, is_valid: bool, message: str):
        """Результат валидации"""
        if not is_valid:
            self.status_bar.showMessage(f"Ошибка валидации: {message}")