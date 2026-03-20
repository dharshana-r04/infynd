from apscheduler.schedulers.background import BackgroundScheduler


scheduler = BackgroundScheduler()


def start_scheduler() -> None:
    if not scheduler.running:
        scheduler.start()


def add_cron_job(job_id: str, fn, cron_kwargs: dict, args: list | None = None) -> str:
    scheduler.add_job(fn, "cron", id=job_id, args=args or [], replace_existing=True, **cron_kwargs)
    return job_id
