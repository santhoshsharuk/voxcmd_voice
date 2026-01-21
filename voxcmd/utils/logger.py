import logging
from colorama import init, Fore, Style

init(autoreset=True)

class VoxLogger:
    def __init__(self, name="VoxCMD"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        if not self.logger.handlers:
            ch = logging.StreamHandler()
            ch.setLevel(logging.INFO)
            formatter = logging.Formatter('%(message)s')
            ch.setFormatter(formatter)
            self.logger.addHandler(ch)

    def log(self, message, level="INFO"):
        if level == "INFO":
            self.logger.info(f"{Fore.CYAN}[VoxCMD]{Style.RESET_ALL} {message}")
        elif level == "SUCCESS":
            self.logger.info(f"{Fore.GREEN}[SUCCESS]{Style.RESET_ALL} {message}")
        elif level == "WARNING":
            self.logger.info(f"{Fore.YELLOW}[WARNING]{Style.RESET_ALL} {message}")
        elif level == "ERROR":
            self.logger.info(f"{Fore.RED}[ERROR]{Style.RESET_ALL} {message}")
        elif level == "INPUT":
            self.logger.info(f"{Fore.MAGENTA}[LISTEN]{Style.RESET_ALL} {message}")

logger = VoxLogger()
