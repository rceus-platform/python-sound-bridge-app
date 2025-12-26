from sound_bridge.workers.celery_app import celery_app


@celery_app.task(bind=True)
def sync_placeholder(self):
    return {"status": "sync task executed"}
