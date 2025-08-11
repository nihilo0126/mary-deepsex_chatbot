"""
遊戲會話管理器
處理會話的創建、管理和記憶摘要
"""

import uuid
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from .models import (
    GameSession, Character, Scene, Event, DialogueMessage, 
    MemorySummary, ChatRequest, ChatResponse
)
# 延遲導入以避免循環依賴
# from .ai_engine import ai_engine
# from .memory_manager import memory_manager

# 設定日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SessionManager:
    """遊戲會話管理器"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.sessions: Dict[str, GameSession] = {}
        self.memory_summaries: Dict[str, List[MemorySummary]] = {}
        
        # 確保資料目錄存在
        os.makedirs(data_dir, exist_ok=True)
        os.makedirs(os.path.join(data_dir, "sessions"), exist_ok=True)
        os.makedirs(os.path.join(data_dir, "summaries"), exist_ok=True)
        
        # 載入現有會話
        self._load_sessions()
    
    def _load_sessions(self):
        """載入現有會話"""
        sessions_dir = os.path.join(self.data_dir, "sessions")
        if not os.path.exists(sessions_dir):
            return
        
        for filename in os.listdir(sessions_dir):
            if filename.endswith('.json'):
                try:
                    filepath = os.path.join(sessions_dir, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        session_data = json.load(f)
                    
                    # 重建會話物件
                    session = GameSession(**session_data)
                    self.sessions[session.id] = session
                    logger.info(f"載入會話: {session.name}")
                    
                except Exception as e:
                    logger.error(f"載入會話失敗 {filename}: {e}")
    
    def _save_session(self, session: GameSession):
        """儲存會話到檔案"""
        try:
            sessions_dir = os.path.join(self.data_dir, "sessions")
            filepath = os.path.join(sessions_dir, f"{session.id}.json")
            
            # 更新時間戳
            session.updated_at = datetime.now()
            session.last_activity = datetime.now()
            
            # 轉換為可序列化的格式
            session_data = session.dict()
            session_data['created_at'] = session.created_at.isoformat()
            session_data['updated_at'] = session.updated_at.isoformat()
            session_data['last_activity'] = session.last_activity.isoformat()
            
            # 處理角色資料
            if session_data.get('characters'):
                logger.info(f"處理 {len(session_data['characters'])} 個角色")
                for char in session_data['characters']:
                    if 'created_at' in char:
                        char['created_at'] = char['created_at'].isoformat()
                    if 'updated_at' in char:
                        char['updated_at'] = char['updated_at'].isoformat()
            else:
                logger.info("會話中沒有角色")
            
            # 處理場景資料
            if session_data.get('scenes'):
                logger.info(f"處理 {len(session_data['scenes'])} 個場景")
                for scene in session_data['scenes']:
                    if 'created_at' in scene:
                        scene['created_at'] = scene['created_at'].isoformat()
                    if 'updated_at' in scene:
                        scene['updated_at'] = scene['updated_at'].isoformat()
            else:
                logger.info("會話中沒有場景")
            
            # 處理事件資料
            if session_data.get('events'):
                for event in session_data['events']:
                    if 'created_at' in event:
                        event['created_at'] = event['created_at'].isoformat()
                    if 'updated_at' in event:
                        event['updated_at'] = event['updated_at'].isoformat()
            
            # 處理對話歷史
            if session_data.get('dialogue_history'):
                for msg in session_data['dialogue_history']:
                    if 'timestamp' in msg:
                        msg['timestamp'] = msg['timestamp'].isoformat()
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, ensure_ascii=False, indent=2)
                
            logger.info(f"會話 {session.name} 儲存成功，角色數量: {len(session.characters)}")
                
        except Exception as e:
            logger.error(f"儲存會話失敗: {e}")
    
    def create_session(self, name: str, description: str = "") -> GameSession:
        """創建新的遊戲會話"""
        session_id = str(uuid.uuid4())
        
        session = GameSession(
            id=session_id,
            name=name,
            description=description
        )
        
        self.sessions[session_id] = session
        self._save_session(session)
        
        logger.info(f"創建新會話: {name}")
        return session
    
    def get_session(self, session_id: str) -> Optional[GameSession]:
        """獲取會話"""
        return self.sessions.get(session_id)
    
    def list_sessions(self) -> List[Dict[str, Any]]:
        """列出所有會話"""
        sessions_info = []
        for session in self.sessions.values():
            sessions_info.append({
                "id": session.id,
                "name": session.name,
                "description": session.description,
                "character_count": len(session.characters),
                "is_active": session.is_active,
                "created_at": session.created_at.isoformat(),
                "last_activity": session.last_activity.isoformat()
            })
        
        return sessions_info
    
    def add_character(self, session_id: str, character: Character) -> bool:
        """添加角色到會話"""
        logger.info(f"嘗試添加角色 {character.name} 到會話 {session_id}")
        
        session = self.get_session(session_id)
        if not session:
            logger.error(f"會話 {session_id} 不存在")
            return False
        
        logger.info(f"找到會話: {session.name}，當前角色數量: {len(session.characters)}")
        
        # 檢查角色名稱是否重複
        if any(char.name == character.name for char in session.characters):
            logger.warning(f"角色名稱重複: {character.name}")
            return False
        
        session.characters.append(character)
        logger.info(f"角色 {character.name} 已添加到會話，新角色數量: {len(session.characters)}")
        
        self._save_session(session)
        
        logger.info(f"添加角色到會話 {session.name}: {character.name}")
        return True
    
    def set_scene(self, session_id: str, scene: Scene) -> bool:
        """設定會話場景（創建或更新）"""
        session = self.get_session(session_id)
        if not session:
            return False
        
        # 如果場景已有ID，更新現有場景
        if scene.id:
            existing_scene = None
            for i, s in enumerate(session.scenes):
                if s.id == scene.id:
                    existing_scene = session.scenes[i]
                    break
            
            if existing_scene:
                # 更新現有場景
                existing_scene.name = scene.name
                existing_scene.description = scene.description
                existing_scene.location = scene.location
                existing_scene.time_period = scene.time_period
                existing_scene.atmosphere = scene.atmosphere
                existing_scene.npcs = scene.npcs
                existing_scene.items = scene.items
                existing_scene.updated_at = datetime.now()
                logger.info(f"更新場景: {scene.name}")
            else:
                # 場景ID不存在，創建新場景
                scene.created_at = datetime.now()
                scene.updated_at = datetime.now()
                session.scenes.append(scene)
                logger.info(f"創建新場景: {scene.name}")
        else:
            # 創建新場景
            scene.id = str(uuid.uuid4())
            scene.created_at = datetime.now()
            scene.updated_at = datetime.now()
            session.scenes.append(scene)
            logger.info(f"創建新場景: {scene.name}")
        
        # 如果是第一個場景，設為活動場景
        if not session.active_scene_id and session.scenes:
            session.active_scene_id = session.scenes[0].id
        
        self._save_session(session)
        return True

    def delete_scene(self, session_id: str, scene_id: str) -> bool:
        """刪除指定場景"""
        session = self.get_session(session_id)
        if not session:
            return False
        
        # 找到並刪除場景
        scene_to_delete = None
        for scene in session.scenes:
            if scene.id == scene_id:
                scene_to_delete = scene
                break
        
        if scene_to_delete:
            session.scenes.remove(scene_to_delete)
            logger.info(f"刪除場景: {scene_to_delete.name}")
            
            # 如果刪除的是活動場景，重新設定活動場景
            if session.active_scene_id == scene_id:
                if session.scenes:
                    session.active_scene_id = session.scenes[0].id
                else:
                    session.active_scene_id = None
            
            self._save_session(session)
            return True
        
        return False

    def set_active_scene(self, session_id: str, scene_id: str) -> bool:
        """設定活動場景"""
        session = self.get_session(session_id)
        if not session:
            return False
        
        # 檢查場景是否存在
        scene_exists = any(scene.id == scene_id for scene in session.scenes)
        if not scene_exists:
            return False
        
        session.active_scene_id = scene_id
        self._save_session(session)
        logger.info(f"設定活動場景: {scene_id}")
        return True

    def get_active_scene(self, session_id: str) -> Optional[Scene]:
        """獲取當前活動場景"""
        session = self.get_session(session_id)
        if not session or not session.active_scene_id:
            return None
        
        for scene in session.scenes:
            if scene.id == session.active_scene_id:
                return scene
        
        return None

    def list_scenes(self, session_id: str) -> List[Scene]:
        """獲取會話的所有場景"""
        session = self.get_session(session_id)
        if not session:
            return []
        
        return session.scenes
    
    def add_event(self, session_id: str, event: Event) -> bool:
        """添加事件到會話"""
        session = self.get_session(session_id)
        if not session:
            return False
        
        session.events.append(event)
        self._save_session(session)
        
        logger.info(f"添加事件到會話 {session.name}: {event.title}")
        return True
    
    def add_dialogue(self, session_id: str, message: DialogueMessage) -> bool:
        """添加對話訊息到會話"""
        session = self.get_session(session_id)
        if not session:
            return False
        
        session.dialogue_history.append(message)
        session.current_turn += 1
        
        # 如果是有角色的對話，提取記憶
        if message.character_id:
            try:
                # 延遲導入以避免循環依賴
                from .memory_manager import memory_manager
                # 提取角色記憶
                memories = memory_manager.extract_memories_from_dialogue(session, recent_messages=5)
                if memories:
                    logger.info(f"為角色 {message.character_name} 提取了 {len(memories)} 個記憶")
            except Exception as e:
                logger.error(f"提取角色記憶失敗: {e}")
        
        # 檢查是否需要生成記憶摘要（每10句對話）
        if len(session.dialogue_history) % 10 == 0:
            self._generate_memory_summary(session)
        
        self._save_session(session)
        
        logger.info(f"添加對話到會話 {session.name}: {message.character_name}")
        return True
    
    def _generate_memory_summary(self, session: GameSession):
        """生成記憶摘要"""
        try:
            # 延遲導入以避免循環依賴
            from .ai_engine import ai_engine
            summary = ai_engine.generate_memory_summary(session)
            if summary:
                if session.id not in self.memory_summaries:
                    self.memory_summaries[session.id] = []
                
                self.memory_summaries[session.id].append(summary)
                
                # 儲存摘要
                self._save_memory_summary(summary)
                
                logger.info(f"為會話 {session.name} 生成記憶摘要")
                
        except Exception as e:
            logger.error(f"生成記憶摘要失敗: {e}")
    
    def _save_memory_summary(self, summary: MemorySummary):
        """儲存記憶摘要"""
        try:
            summaries_dir = os.path.join(self.data_dir, "summaries")
            filepath = os.path.join(summaries_dir, f"{summary.id}.json")
            
            summary_data = summary.dict()
            summary_data['created_at'] = summary.created_at.isoformat()
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(summary_data, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            logger.error(f"儲存記憶摘要失敗: {e}")
    
    def get_memory_summaries(self, session_id: str) -> List[MemorySummary]:
        """獲取會話的記憶摘要"""
        return self.memory_summaries.get(session_id, [])
    
    def process_chat(self, request: ChatRequest) -> ChatResponse:
        """處理聊天請求"""
        session = self.get_session(request.session_id)
        if not session:
            return ChatResponse(
                message="會話不存在",
                character_name="系統",
                context={"error": "session_not_found"}
            )
        
        # 添加使用者訊息到對話歷史
        user_message = DialogueMessage(
            id=str(uuid.uuid4()),
            character_id=request.character_id,
            character_name="玩家",
            content=request.message,
            message_type="user_input"
        )
        
        self.add_dialogue(request.session_id, user_message)
        
        # 延遲導入以避免循環依賴
        from .ai_engine import ai_engine
        # 生成AI回應
        ai_response = ai_engine.generate_response(request, session)
        
        # 添加AI回應到對話歷史
        ai_message = DialogueMessage(
            id=str(uuid.uuid4()),
            character_name=ai_response.character_name,
            content=ai_response.message,
            message_type="ai_response",
            context=ai_response.context
        )
        
        self.add_dialogue(request.session_id, ai_message)
        
        return ai_response
    
    def delete_session(self, session_id: str) -> bool:
        """刪除會話"""
        if session_id not in self.sessions:
            return False
        
        session = self.sessions[session_id]
        
        # 刪除會話檔案
        try:
            sessions_dir = os.path.join(self.data_dir, "sessions")
            filepath = os.path.join(sessions_dir, f"{session_id}.json")
            if os.path.exists(filepath):
                os.remove(filepath)
        except Exception as e:
            logger.error(f"刪除會話檔案失敗: {e}")
        
        # 從記憶中移除
        del self.sessions[session_id]
        if session_id in self.memory_summaries:
            del self.memory_summaries[session_id]
        
        logger.info(f"刪除會話: {session.name}")
        return True
    
    def export_session(self, session_id: str, format: str = "json") -> Optional[str]:
        """匯出會話資料"""
        session = self.get_session(session_id)
        if not session:
            return None
        
        try:
            if format.lower() == "json":
                # 轉換為可序列化的格式
                session_data = session.dict()
                session_data['created_at'] = session.created_at.isoformat()
                session_data['updated_at'] = session.updated_at.isoformat()
                session_data['last_activity'] = session.last_activity.isoformat()
                
                # 處理所有時間戳
                for char in session_data['characters']:
                    char['created_at'] = char['created_at'].isoformat()
                    char['updated_at'] = char['updated_at'].isoformat()
                
                if session_data['current_scene']:
                    scene = session_data['current_scene']
                    scene['created_at'] = scene['created_at'].isoformat()
                    scene['updated_at'] = scene['updated_at'].isoformat()
                
                for event in session_data['events']:
                    event['created_at'] = event['created_at'].isoformat()
                    event['updated_at'] = event['updated_at'].isoformat()
                
                for msg in session_data['dialogue_history']:
                    msg['timestamp'] = msg['timestamp'].isoformat()
                
                return json.dumps(session_data, ensure_ascii=False, indent=2)
            
            else:
                logger.error(f"不支援的匯出格式: {format}")
                return None
                
        except Exception as e:
            logger.error(f"匯出會話失敗: {e}")
            return None

# 全域會話管理器實例
session_manager = SessionManager()

# 記憶相關的便捷方法
def get_character_memories(character_id: str, memory_type: str = None, min_importance: int = 1) -> List[Dict[str, Any]]:
    """獲取角色記憶"""
    # 延遲導入以避免循環依賴
    from .memory_manager import memory_manager
    return memory_manager.get_character_memories(character_id, memory_type, min_importance)

def recall_character_memories(character_id: str, context: str, limit: int = 5) -> List[Dict[str, Any]]:
    """回憶角色記憶"""
    memories = memory_manager.recall_memory(character_id, context, limit)
    return [memory.dict() for memory in memories]

def add_character_memory(character_id: str, session_id: str, memory_type: str, content: str, importance: int = 5) -> Dict[str, Any]:
    """添加角色記憶"""
    memory = memory_manager.add_memory(character_id, session_id, memory_type, content, importance)
    return memory.dict()

def get_memory_statistics(character_id: str) -> Dict[str, Any]:
    """獲取記憶統計信息"""
    return memory_manager.get_memory_statistics(character_id)

def forget_character_memory(memory_id: str, character_id: str) -> bool:
    """遺忘角色記憶"""
    try:
        memory_manager.forget_memory(memory_id, character_id)
        return True
    except Exception as e:
        logger.error(f"遺忘記憶失敗: {e}")
        return False

def generate_character_memory_summary(session_id: str, character_id: str) -> Optional[str]:
    """為角色生成記憶摘要"""
    try:
        session = session_manager.get_session(session_id)
        if not session:
            return None
        
        # 延遲導入以避免循環依賴
        from .ai_engine import ai_engine
        summary = ai_engine.generate_character_memory_summary(character_id, session)
        return summary
        
    except Exception as e:
        logger.error(f"生成角色記憶摘要失敗: {e}")
        return None
