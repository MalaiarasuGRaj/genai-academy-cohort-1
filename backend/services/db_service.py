import os
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime, timezone
from services.logger import logger

Base = declarative_base()

class TaskRecord(Base):
    __tablename__ = 'tasks'
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String, default="pending")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class EventRecord(Base):
    __tablename__ = 'events'
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String, nullable=False)
    start_time = Column(String, nullable=False)
    end_time = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class NoteRecord(Base):
    __tablename__ = 'notes'
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class ExecutionLog(Base):
    __tablename__ = 'execution_logs'
    id = Column(Integer, primary_key=True, autoincrement=True)
    agent = Column(String, nullable=False)
    action = Column(String, nullable=False)
    details = Column(JSON, nullable=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class DBService:
    def __init__(self, db_path="sqlite:///./chief_of_staff.db"):
        self.engine = create_engine(db_path, connect_args={"check_same_thread": False})
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()

    def add_task(self, title: str, description: str = "", status: str = "pending"):
        task = TaskRecord(title=title, description=description, status=status)
        self.session.add(task)
        self.session.commit()
        return task.id

    def get_tasks(self):
        return [{"id": t.id, "title": t.title, "description": t.description, "status": t.status} 
                for t in self.session.query(TaskRecord).all()]

    def add_event(self, title: str, start_time: str, end_time: str, description: str = ""):
        event = EventRecord(title=title, start_time=start_time, end_time=end_time, description=description)
        self.session.add(event)
        self.session.commit()
        return event.id

    def get_events(self):
        return [{"id": e.id, "title": e.title, "start_time": e.start_time, "end_time": e.end_time, "description": e.description}
                for e in self.session.query(EventRecord).all()]

    def add_note(self, title: str, content: str):
        note = NoteRecord(title=title, content=content)
        self.session.add(note)
        self.session.commit()
        return note.id
        
    def get_notes(self):
         return [{"id": n.id, "title": n.title, "content": n.content}
                for n in self.session.query(NoteRecord).all()]

    def log_execution(self, agent: str, action: str, details: dict):
        log_entry = ExecutionLog(agent=agent, action=action, details=details)
        self.session.add(log_entry)
        self.session.commit()
        return log_entry.id

    def get_logs(self):
        return [{"id": l.id, "agent": l.agent, "action": l.action, "details": l.details, "timestamp": l.timestamp.isoformat()}
                for l in self.session.query(ExecutionLog).all()]

    def clear_history(self):
        try:
            self.session.query(TaskRecord).delete()
            self.session.query(EventRecord).delete()
            self.session.query(NoteRecord).delete()
            self.session.query(ExecutionLog).delete()
            self.session.commit()
            return True
        except Exception as e:
            self.session.rollback()
            logger.log("System", f"Error clearing history: {str(e)}")
            return False

# Singleton instance
db = DBService()
