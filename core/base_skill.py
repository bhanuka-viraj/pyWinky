import abc
import logging
from datetime import datetime
from colorama import Fore, Style, init

init(autoreset=True)

class BaseAgencySkill(abc.ABC):
    def __init__(self, name: str):
        self.name = name
        self.logger = self._setup_logger()

    def _setup_logger(self):
        logger = logging.getLogger(self.name)
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        return logger

    def log(self, message: str, level: str = "info"):
        """Logs a message with color coding."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        prefix = f"[{timestamp}] [{self.name}]"
        
        if level.lower() == "info":
            print(f"{Fore.CYAN}{prefix} {message}{Style.RESET_ALL}")
            self.logger.info(message)
        elif level.lower() == "success":
            print(f"{Fore.GREEN}{prefix} {message}{Style.RESET_ALL}")
            self.logger.info(message)
        elif level.lower() == "warning":
            print(f"{Fore.YELLOW}{prefix} {message}{Style.RESET_ALL}")
            self.logger.warning(message)
        elif level.lower() == "error":
            print(f"{Fore.RED}{prefix} {message}{Style.RESET_ALL}")
            self.logger.error(message)

    @abc.abstractmethod
    def execute(self, task_description: str, **kwargs):
        """Main execution method for the skill."""
        pass
