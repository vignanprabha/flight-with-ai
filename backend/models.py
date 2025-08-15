from sqlalchemy import Column, String, Enum, DateTime, Text, ForeignKey, DECIMAL, JSON, Integer, UniqueConstraint
from sqlalchemy.sql import func
import enum
from database import Base  # absolute import so it works from root or backend

class Level(str, enum.Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"

class State(str, enum.Enum):
    active = "active"
    completed = "completed"
    abandoned = "abandoned"

class User(Base):
    __tablename__ = "users"
    id = Column(String(36), primary_key=True)
    display_name = Column(String(80), unique=True, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

class Image(Base):
    __tablename__ = "images"
    id = Column(String(36), primary_key=True)
    level = Column(Enum(Level), nullable=False)
    file_path = Column(String(255), nullable=False)
    original_prompt = Column(Text, nullable=False)
    negative_prompt = Column(Text)
    generator_model = Column(String(80))
    seed = Column(Integer)
    meta = Column(JSON)
    active = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())

class LevelSession(Base):
    __tablename__ = "level_sessions"
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    level = Column(Enum(Level), nullable=False)
    state = Column(Enum(State), default=State.active, nullable=False)
    image_count = Column(Integer, nullable=False, default=3)
    total_score = Column(DECIMAL(6,2))
    created_at = Column(DateTime, server_default=func.now())
    completed_at = Column(DateTime)
    __table_args__ = (UniqueConstraint('user_id','level', name='uniq_user_level'),)

class LevelSessionImage(Base):
    __tablename__ = "level_session_images"
    id = Column(String(36), primary_key=True)
    level_session_id = Column(String(36), ForeignKey("level_sessions.id", ondelete="CASCADE"), nullable=False)
    image_id = Column(String(36), ForeignKey("images.id"), nullable=False)
    position = Column(Integer, nullable=False)  # 1..image_count
    user_prompt = Column(Text)
    score = Column(DECIMAL(5,2))
    created_at = Column(DateTime, server_default=func.now())
    __table_args__ = (UniqueConstraint('level_session_id','position', name='uniq_sess_pos'),)
