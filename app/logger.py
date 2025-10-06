import logging
import logging.handlers
import os

LOG_DIR = "logs"

log_file = "app.log"

os.makedirs(LOG_DIR, exist_ok=True)

log_file = os.path.join(LOG_DIR, log_file)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(filename)s] %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)

def get_logger(name):
    return logging.getLogger(name)