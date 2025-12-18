import re
from abc import ABC, abstractmethod
from typing import Optional, Pattern


class SearchMethod(ABC):
    """Абстрактная класс поиска"""

    @abstractmethod
    def search(self, text: str, word: str) -> bool:
        """Поиск слова в тексте"""
        pass


class FindWordMethod(SearchMethod):
    """Точное слово (без учета регистра)"""

    def __init__(self):
        self._cache: dict[str, Pattern] = {}

    def search(self, text: str, word: str) -> bool:
        """Ищет точное слово по условиям"""
        if not text or not word:
            return False

        if word not in self._cache:
            pattern = r'\b' + re.escape(word) + r'\b'
            self._cache[word] = re.compile(pattern, re.IGNORECASE)

        return bool(self._cache[word].search(text))


class SubstringMethod(SearchMethod):
    """Поиск подстроки"""

    def search(self, text: str, word: str) -> bool:
        """Ищет подстроку"""
        if not text or not word:
            return False
        return word.lower() in text.lower()


class SearchContext:
    """Контекст для использования методов поиска"""

    def __init__(self, method: Optional[SearchMethod] = None):
        self._method = method or FindWordMethod()

    def set_method(self, method: SearchMethod):
        """Устанавливает метод поиска"""
        self._method = method

    def execute_search(self, text: str, word: str) -> bool:
        """Выполняет поиск"""
        return self._method.search(text, word)