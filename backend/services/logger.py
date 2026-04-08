# Remove top-level import to break circular dependency
# from services.db_service import db

class LoggerService:
    @staticmethod
    def log(agent: str, action: str, details: dict = None):
        """
        Logs the action of an agent to the database.
        """
        from services.db_service import db
        if details is None:
            details = {}
        print(f"[{agent}] {action}: {details}")
        db.log_execution(agent=agent, action=action, details=details)

logger = LoggerService()
