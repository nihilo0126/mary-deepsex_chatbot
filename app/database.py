"""
DeepSex TRPG System - 資料庫配置
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
import os
from pathlib import Path

# 資料庫配置
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./trpg.db")

# 創建資料庫引擎
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)

# 創建會話工廠
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 創建基礎類別
Base = declarative_base()

# 資料庫模型
class Session(Base):
    """會話模型"""
    __tablename__ = "sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 關聯
    characters = relationship("Character", back_populates="session", cascade="all, delete-orphan")
    scenes = relationship("Scene", back_populates="session", cascade="all, delete-orphan")
    messages = relationship("Message", back_populates="session", cascade="all, delete-orphan")
    summaries = relationship("Summary", back_populates="session", cascade="all, delete-orphan")

class Character(Base):
    """角色模型"""
    __tablename__ = "characters"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False)
    name = Column(String(255), nullable=False, index=True)
    char_class = Column(String(100), nullable=False)
    level = Column(Integer, default=1)
    background = Column(Text)
    personality = Column(Text)
    appearance = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 關聯
    session = relationship("Session", back_populates="characters")
    messages = relationship("Message", back_populates="character")

class Scene(Base):
    """場景模型"""
    __tablename__ = "scenes"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=False)
    location = Column(String(255))
    time = Column(String(255))
    atmosphere = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 關聯
    session = relationship("Session", back_populates="scenes")
    messages = relationship("Message", back_populates="scene")

class Message(Base):
    """聊天訊息模型"""
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False)
    character_id = Column(Integer, ForeignKey("characters.id"))
    scene_id = Column(Integer, ForeignKey("scenes.id"))
    content = Column(Text, nullable=False)
    sender_type = Column(String(20), nullable=False, index=True)  # user, ai, system
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # 關聯
    session = relationship("Session", back_populates="messages")
    character = relationship("Character", back_populates="messages")
    scene = relationship("Scene", back_populates="messages")

class Summary(Base):
    """記憶摘要模型"""
    __tablename__ = "summaries"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False)
    content = Column(Text, nullable=False)
    message_count = Column(Integer, default=0)  # 摘要包含的訊息數量
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 關聯
    session = relationship("Session", back_populates="summaries")

class SystemConfig(Base):
    """系統配置模型"""
    __tablename__ = "system_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, nullable=False, index=True)
    value = Column(Text)
    description = Column(Text)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

# 資料庫工具函數
def get_db():
    """獲取資料庫會話"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """初始化資料庫"""
    # 創建所有表
    Base.metadata.create_all(bind=engine)
    
    # 創建預設配置
    db = SessionLocal()
    try:
        # 檢查是否已有配置
        existing_config = db.query(SystemConfig).filter(SystemConfig.key == "version").first()
        if not existing_config:
            # 創建預設配置
            default_configs = [
                SystemConfig(
                    key="version",
                    value="1.0.0",
                    description="系統版本"
                ),
                SystemConfig(
                    key="summary_interval",
                    value="10",
                    description="自動摘要間隔（訊息數量）"
                ),
                SystemConfig(
                    key="max_summary_length",
                    value="500",
                    description="摘要最大長度"
                ),
                SystemConfig(
                    key="model_path",
                    value="models/Tifa-DeepsexV2-7b-0218-Q8.gguf",
                    description="AI 模型檔案路徑"
                )
            ]
            
            for config in default_configs:
                db.add(config)
            
            db.commit()
            print("✅ 預設配置創建完成")
    except Exception as e:
        print(f"⚠️  創建預設配置失敗: {e}")
        db.rollback()
    finally:
        db.close()

def get_config(key: str, default=None):
    """獲取系統配置"""
    db = SessionLocal()
    try:
        config = db.query(SystemConfig).filter(SystemConfig.key == key).first()
        return config.value if config else default
    finally:
        db.close()

def set_config(key: str, value: str, description: str = None):
    """設置系統配置"""
    db = SessionLocal()
    try:
        config = db.query(SystemConfig).filter(SystemConfig.key == key).first()
        if config:
            config.value = value
            if description:
                config.description = description
        else:
            config = SystemConfig(key=key, value=value, description=description)
            db.add(config)
        
        db.commit()
        return True
    except Exception as e:
        print(f"設置配置失敗: {e}")
        db.rollback()
        return False
    finally:
        db.close()

# 初始化資料庫
if __name__ == "__main__":
    init_db()
    print("資料庫初始化完成")
