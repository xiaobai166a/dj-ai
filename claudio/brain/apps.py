from django.apps import AppConfig

class BrainConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'claudio.brain'
    verbose_name = 'Claudio 大脑'

class IntegrationsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'claudio.integrations'
    verbose_name = 'Claudio 集成'
