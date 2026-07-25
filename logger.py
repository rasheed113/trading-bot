import logging
import os

def setup_logger(name="GoldBot"):
    """
    Console aur File dono ke liye structured logger set karta hai.
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Clean existing handlers to avoid duplicates
    if logger.hasHandlers():
        logger.handlers.clear()

    # Log format: [TIMESTAMP] [LEVEL] [LOGGER_NAME]: Message
    formatter = logging.Formatter('[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s', datefmt='%Y-%m-%d %H:%M:%S')

    # 1. Terminal Output Handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 2. File Output Handler (trading.log file me save karega)
    file_handler = logging.FileHandler("trading.log", encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger

# Quick Test Code
if __name__ == "__main__":
    log = setup_logger("TestLogger")
    log.info("Logger setup bilkul ready hai!")
    log.warning("Yeh ek test warning message hai.")
    log.error("Yeh ek test error message hai.")
