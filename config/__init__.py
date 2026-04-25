"""
Claudio 项目的根级别 __init__ 
"""
from .celery import app as celery_app

__all__ = ('celery_app',)
