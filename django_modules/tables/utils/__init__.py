# django_modules/tables/utils/__init__.py
"""Публичный API утилит таблиц."""

from .sorting import allowed_sorts, build_sort_url, resolve_sort, toggle_sort

__all__ = ["allowed_sorts", "build_sort_url", "resolve_sort", "toggle_sort"]
