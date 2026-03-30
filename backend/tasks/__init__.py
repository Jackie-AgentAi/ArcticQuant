from celery import Celery
from celery.schedules import crontab
from backend.app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "arcticquant",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=False,
    task_track_started=True,
    task_time_limit=3600,
    worker_prefetch_multiplier=1,
    task_routes={
        "backend.tasks.data_tasks.*": {"queue": "data"},
        "backend.tasks.model_tasks.*": {"queue": "models"},
        "backend.tasks.trading_tasks.*": {"queue": "trading"},
    },
    beat_schedule={
        # ==================== 交易日任务 ====================
        # 盘前准备 (9:00)
        "pre-market-preparation": {
            "task": "backend.tasks.trading_tasks.sync_positions",
            "schedule": crontab(hour=9, minute=0, day_of_week="1-5"),
            "options": {"queue": "trading"},
        },
        # 实时行情同步 (交易时间内每3分钟, 9:30-15:00)
        "realtime-quotes-sync": {
            "task": "backend.tasks.data_tasks.sync_realtime_quotes",
            "schedule": crontab(minute="*/3", hour="9-15", day_of_week="1-5"),
            "options": {"queue": "data"},
        },
        # 分钟K线同步 (交易时间内每5分钟, 9:30-15:00)
        "minute-kline-sync": {
            "task": "backend.tasks.data_tasks.sync_minute_kline",
            "schedule": crontab(minute="*/5", hour="9-15", day_of_week="1-5"),
            "args": [None, "1"],  # None表示同步活跃股票，1表示1分钟K线
            "options": {"queue": "data"},
        },
        # 数据源验证 (每日收盘后 16:15)
        "data-validation": {
            "task": "backend.tasks.data_tasks.validate_data_sources",
            "schedule": crontab(hour=16, minute=15, day_of_week="1-5"),
            "options": {"queue": "data"},
        },
        # 盘中监控 (每5分钟, 9:30-15:00)
        "intraday-risk-monitor": {
            "task": "backend.tasks.trading_tasks.check_stop_loss",
            "schedule": crontab(minute="*/5", hour="9-15", day_of_week="1-5"),
            "args": ["default"],
            "options": {"queue": "trading"},
        },
        # 收盘后数据更新 (16:00)
        "daily-data-update": {
            "task": "backend.tasks.data_tasks.update_daily_data",
            "schedule": crontab(hour=16, minute=0, day_of_week="1-5"),
            "options": {"queue": "data"},
        },
        # 因子计算 (16:30)
        "daily-factor-calculation": {
            "task": "backend.tasks.data_tasks.calculate_factors",
            "schedule": crontab(hour=16, minute=30, day_of_week="1-5"),
            "options": {"queue": "data"},
        },
        # AI 信号生成 (17:00)
        "daily-signal-generation": {
            "task": "backend.tasks.trading_tasks.execute_scheduled_trades",
            "schedule": crontab(hour=17, minute=0, day_of_week="1-5"),
            "options": {"queue": "trading"},
        },
        # 每日报告 (18:00)
        "daily-report-generation": {
            "task": "backend.tasks.trading_tasks.generate_daily_report",
            "schedule": crontab(hour=18, minute=0, day_of_week="1-5"),
            "args": ["default"],
            "options": {"queue": "trading"},
        },
        # 新闻抓取 (每30分钟)
        "news-fetch": {
            "task": "backend.tasks.data_tasks.fetch_stock_news",
            "schedule": crontab(minute="*/30", hour="8-20"),
            "args": ["all", 1],
            "options": {"queue": "data"},
        },
        # ==================== 周期性维护 ====================
        # 模型更新检查 (每日6:00)
        "daily-model-check": {
            "task": "backend.tasks.model_tasks.check_model_updates",
            "schedule": crontab(hour=6, minute=0),
            "options": {"queue": "models"},
        },
        # 模型训练 (每周日2:00)
        "weekly-model-training": {
            "task": "backend.tasks.model_tasks.train_all_models",
            "schedule": crontab(hour=2, minute=0, day_of_week=0),
            "options": {"queue": "models"},
        },
        # 数据清理 (每周一3:00)
        "weekly-data-cleanup": {
            "task": "backend.tasks.data_tasks.cleanup_expired_data",
            "schedule": crontab(hour=3, minute=0, day_of_week=1),
            "args": [90],
            "options": {"queue": "data"},
        },
        # 模型性能评估 (每月1日4:00)
        "monthly-model-evaluation": {
            "task": "backend.tasks.model_tasks.evaluate_model_performance",
            "schedule": crontab(hour=4, minute=0, day_of_month=1),
            "args": ["all"],
            "options": {"queue": "models"},
        },
    },
)

celery_app.autodiscover_tasks(["backend.tasks"])
