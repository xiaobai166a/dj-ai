from datetime import datetime, timedelta
from django.utils import timezone
from django.db import models
from claudio.core.models import ScheduledTask, MoodRecord, ChatMessage, DJState
import logging

logger = logging.getLogger(__name__)

class Scheduler:
    """节律调度器"""
    
    TIME_SLOTS = {
        'morning': (7, 0),      # 07:00
        'early_work': (9, 0),   # 09:00
        'noon': (12, 0),        # 12:00
        'afternoon': (15, 0),   # 15:00
        'evening': (18, 0),     # 18:00
        'night': (22, 0),       # 22:00
    }
    
    @staticmethod
    def schedule_daily_tasks(user_id: str):
        """安排每日任务"""
        now = timezone.now()
        today = now.date()
        
        tasks = [
            {
                'type': 'planning',
                'time': Scheduler.TIME_SLOTS['morning'],
                'description': '早上规划'
            },
            {
                'type': 'morning_brief',
                'time': Scheduler.TIME_SLOTS['early_work'],
                'description': '早间简报'
            },
            {
                'type': 'mood_check',
                'time': Scheduler.TIME_SLOTS['noon'],
                'description': '中午心情检查'
            },
            {
                'type': 'mood_check',
                'time': Scheduler.TIME_SLOTS['evening'],
                'description': '晚间心情检查'
            },
        ]
        
        for task in tasks:
            scheduled_time = timezone.make_aware(
                datetime.combine(today, timezone.datetime.time(task['time'][0], task['time'][1]))
            )
            
            # 检查是否已存在
            existing = ScheduledTask.objects.filter(
                user_id=user_id,
                task_type=task['type'],
                scheduled_at__date=today
            ).exists()
            
            if not existing:
                ScheduledTask.objects.create(
                    user_id=user_id,
                    task_type=task['type'],
                    scheduled_at=scheduled_time,
                    status='pending'
                )
    
    @staticmethod
    def get_pending_tasks(user_id: str) -> list:
        """获取待执行任务"""
        now = timezone.now()
        return ScheduledTask.objects.filter(
            user_id=user_id,
            status='pending',
            scheduled_at__lte=now
        ).order_by('scheduled_at')
    
    @staticmethod
    def execute_task(task: ScheduledTask) -> dict:
        """执行任务"""
        result = {
            'task_id': task.id,
            'type': task.task_type,
            'status': 'success',
            'output': {}
        }
        
        try:
            if task.task_type == 'planning':
                result['output'] = Scheduler._execute_planning(task.user_id)
            elif task.task_type == 'morning_brief':
                result['output'] = Scheduler._execute_morning_brief(task.user_id)
            elif task.task_type == 'mood_check':
                result['output'] = Scheduler._execute_mood_check(task.user_id)
            
            task.executed_at = timezone.now()
            task.result = result['output']
            task.status = 'completed'
            
        except Exception as e:
            logger.error(f"Task execution error: {e}")
            result['status'] = 'failed'
            result['error'] = str(e)
            task.status = 'failed'
        
        task.save()
        return result
    
    @staticmethod
    def _execute_planning(user_id: str) -> dict:
        """执行规划任务"""
        return {
            'title': '早上规划',
            'message': '开始一天的规划...'
        }
    
    @staticmethod
    def _execute_morning_brief(user_id: str) -> dict:
        """执行早间简报"""
        return {
            'title': '早间简报',
            'message': '现在为你播报早间简报...'
        }
    
    @staticmethod
    def _execute_mood_check(user_id: str) -> dict:
        """执行心情检查"""
        return {
            'title': '心情检查',
            'message': '来，告诉我你现在的心情...'
        }

class MoodAnalyzer:
    """心情分析器"""
    
    MOOD_KEYWORDS = {
        'happy': ['开心', '高兴', '快乐', '棒', '很好'],
        'sad': ['伤心', '难过', '不好', '糟糕', '沮丧'],
        'energetic': ['兴奋', '激动', '精力充沛', '元气'],
        'calm': ['平静', '放松', '舒服', '冷静'],
        'focused': ['专注', '集中', '工作', '学习'],
        'stressed': ['压力', '紧张', '生气', '烦恼'],
    }
    
    @staticmethod
    def analyze_mood(user_input: str, context: str = '') -> dict:
        """分析用户心情"""
        combined_text = (user_input + ' ' + context).lower()
        
        detected_mood = None
        max_score = 0
        
        for mood, keywords in MoodAnalyzer.MOOD_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in combined_text)
            if score > max_score:
                max_score = score
                detected_mood = mood
        
        confidence = min(max_score / 3.0, 1.0)  # 规范化置信度
        
        return {
            'mood': detected_mood or 'neutral',
            'confidence': confidence,
            'keywords_found': max_score
        }
