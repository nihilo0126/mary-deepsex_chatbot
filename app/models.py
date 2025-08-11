"""
TRPG系統資料模型
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class CharacterClass(str, Enum):
    """角色職業類型"""
    WARRIOR = "warrior"
    MAGE = "mage"
    ROGUE = "rogue"
    CLERIC = "cleric"
    RANGER = "ranger"
    PALADIN = "paladin"
    WARLOCK = "warlock"
    DRUID = "druid"
    MONK = "monk"
    BARD = "bard"
    CUSTOM = "custom"

class Character(BaseModel):
    """角色資料模型"""
    id: Optional[str] = Field(default=None, description="角色唯一識別碼")
    name: str = Field(description="角色名稱")
    class_type: CharacterClass = Field(description="角色職業")
    level: int = Field(default=1, ge=1, le=100, description="角色等級")
    gender: str = Field(default="", description="角色性別")
    
    # 基本屬性
    strength: int = Field(default=10, ge=1, le=20, description="力量")
    dexterity: int = Field(default=10, ge=1, le=20, description="敏捷")
    constitution: int = Field(default=10, ge=1, le=20, description="體質")
    intelligence: int = Field(default=10, ge=1, le=20, description="智力")
    wisdom: int = Field(default=10, ge=1, le=20, description="感知")
    charisma: int = Field(default=10, ge=1, le=20, description="魅力")
    
    # 詳細設定
    background: str = Field(default="", description="角色背景故事")
    personality: str = Field(default="", description="性格特點")
    appearance: str = Field(default="", description="外觀描述")
    equipment: List[str] = Field(default_factory=list, description="裝備列表")
    skills: List[str] = Field(default_factory=list, description="技能列表")
    
    # 記憶系統
    memory_capacity: int = Field(default=100, ge=10, le=1000, description="記憶容量")
    memory_retention: float = Field(default=0.8, ge=0.1, le=1.0, description="記憶保留率")
    
    # 元資料
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class Scene(BaseModel):
    """場景設定模型"""
    id: Optional[str] = Field(default=None, description="場景唯一識別碼")
    name: str = Field(description="場景名稱")
    description: str = Field(description="場景描述")
    location: str = Field(default="", description="地理位置")
    time_period: str = Field(default="", description="時間背景")
    atmosphere: str = Field(default="", description="氛圍描述")
    npcs: List[str] = Field(default_factory=list, description="場景中的NPC")
    items: List[str] = Field(default_factory=list, description="場景中的物品")
    
    # 元資料
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class Event(BaseModel):
    """事件模型"""
    id: Optional[str] = Field(default=None, description="事件唯一識別碼")
    title: str = Field(description="事件標題")
    description: str = Field(description="事件描述")
    event_type: str = Field(description="事件類型")
    characters_involved: List[str] = Field(default_factory=list, description="相關角色")
    scene_id: Optional[str] = Field(default=None, description="發生場景")
    consequences: List[str] = Field(default_factory=list, description="事件後果")
    
    # 元資料
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class DialogueMessage(BaseModel):
    """對話訊息模型"""
    id: Optional[str] = Field(default=None, description="訊息唯一識別碼")
    character_id: Optional[str] = Field(default=None, description="發送角色ID")
    character_name: str = Field(description="發送角色名稱")
    content: str = Field(description="訊息內容")
    message_type: str = Field(default="dialogue", description="訊息類型")
    timestamp: datetime = Field(default_factory=datetime.now)
    
    # 用於AI生成的額外資訊
    context: Optional[Dict[str, Any]] = Field(default=None, description="上下文資訊")
    emotion: Optional[str] = Field(default=None, description="情感狀態")
    action: Optional[str] = Field(default=None, description="相關動作")

class GameSession(BaseModel):
    """遊戲會話模型"""
    id: str = Field(description="會話唯一識別碼")
    name: str = Field(description="會話名稱")
    description: str = Field(default="", description="會話描述")
    
    # 會話內容
    characters: List[Character] = Field(default_factory=list, description="角色列表")
    scenes: List[Scene] = Field(default_factory=list, description="場景列表")
    active_scene_id: Optional[str] = Field(default=None, description="當前活動場景ID")
    events: List[Event] = Field(default_factory=list, description="已發生事件")
    dialogue_history: List[DialogueMessage] = Field(default_factory=list, description="對話歷史")
    
    # 遊戲狀態
    is_active: bool = Field(default=True, description="會話是否活躍")
    current_turn: int = Field(default=0, description="當前回合數")
    
    # 元資料
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)

class MemorySummary(BaseModel):
    """記憶摘要模型"""
    id: Optional[str] = Field(default=None, description="摘要唯一識別碼")
    session_id: str = Field(description="相關會話ID")
    summary_text: str = Field(description="摘要內容")
    key_points: List[str] = Field(default_factory=list, description="關鍵點")
    characters_mentioned: List[str] = Field(default_factory=list, description="提及的角色")
    events_mentioned: List[str] = Field(default_factory=list, description="提及的事件")
    
    # 摘要範圍
    start_message_id: str = Field(description="開始訊息ID")
    end_message_id: str = Field(description="結束訊息ID")
    message_count: int = Field(description="包含訊息數量")
    
    # 元資料
    created_at: datetime = Field(default_factory=datetime.now)

class ChatRequest(BaseModel):
    """聊天請求模型"""
    message: str = Field(description="使用者輸入的訊息")
    character_id: Optional[str] = Field(default=None, description="發送角色ID")
    session_id: str = Field(description="遊戲會話ID")
    context: Optional[Dict[str, Any]] = Field(default=None, description="額外上下文")

class ChatResponse(BaseModel):
    """聊天回應模型"""
    message: str = Field(description="AI回應的訊息")
    character_name: str = Field(description="回應角色名稱")
    timestamp: datetime = Field(default_factory=datetime.now)
    context: Optional[Dict[str, Any]] = Field(default=None, description="回應上下文")
    suggested_actions: List[str] = Field(default_factory=list, description="建議動作")

class CharacterMemory(BaseModel):
    """角色記憶模型"""
    id: Optional[str] = Field(default=None, description="記憶唯一識別碼")
    character_id: str = Field(description="角色ID")
    session_id: str = Field(description="會話ID")
    
    # 記憶內容
    memory_type: str = Field(description="記憶類型")
    content: str = Field(description="記憶內容")
    importance: int = Field(default=5, ge=1, le=10, description="重要性等級")
    emotional_impact: str = Field(default="neutral", description="情感影響")
    
    # 記憶關聯
    related_characters: List[str] = Field(default_factory=list, description="相關角色")
    related_events: List[str] = Field(default_factory=list, description="相關事件")
    related_locations: List[str] = Field(default_factory=list, description="相關地點")
    
    # 記憶狀態
    is_active: bool = Field(default=True, description="記憶是否活躍")
    recall_count: int = Field(default=0, description="回憶次數")
    last_recalled: Optional[datetime] = Field(default=None, description="最後回憶時間")
    
    # 元資料
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    expires_at: Optional[datetime] = Field(default=None, description="記憶過期時間")

class MemoryType(str, Enum):
    """記憶類型枚舉"""
    DIALOGUE = "dialogue"           # 對話記憶
    EVENT = "event"                 # 事件記憶
    RELATIONSHIP = "relationship"    # 關係記憶
    LOCATION = "location"           # 地點記憶
    ITEM = "item"                   # 物品記憶
    EMOTION = "emotion"             # 情感記憶
    KNOWLEDGE = "knowledge"         # 知識記憶
    EXPERIENCE = "experience"       # 經驗記憶
