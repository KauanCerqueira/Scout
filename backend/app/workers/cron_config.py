from rq import cron

from .tasks import enqueue_daily_discovery

# 11:00 UTC = 08:00 em BrasÃ­lia durante o horÃ¡rio padrÃ£o atual.
cron.register(enqueue_daily_discovery, "scout-discovery", cron="0 11 * * *", job_timeout=900)
