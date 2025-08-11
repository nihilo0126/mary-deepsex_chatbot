"""
角色記憶管理器
處理角色記憶的提取、存儲、檢索和管理
"""

import uuid
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import logging
from collections import defaultdict

from .models import (
    Character, CharacterMemory, MemoryType, DialogueMessage, 
    Event, Scene, GameSession
)
# 延遲導入以避免循環依賴
# from .ai_engine import ai_engine

# 設定日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MemoryManager:
    """角色記憶管理器"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.character_memories: Dict[str, List[CharacterMemory]] = defaultdict(list)
        
        # 確保記憶目錄存在
        os.makedirs(os.path.join(data_dir, "memories"), exist_ok=True)
        
        # 載入現有記憶
        self._load_memories()
    
    def _load_memories(self):
        """載入現有記憶"""
        memories_dir = os.path.join(self.data_dir, "memories")
        if not os.path.exists(memories_dir):
            return
        
        for filename in os.listdir(memories_dir):
            if filename.endswith('.json'):
                try:
                    filepath = os.path.join(memories_dir, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        memory_data = json.load(f)
                    
                    # 重建記憶物件
                    memory = CharacterMemory(**memory_data)
                    self.character_memories[memory.character_id].append(memory)
                    logger.info(f"載入角色 {memory.character_id} 的記憶: {memory.memory_type}")
                    
                except Exception as e:
                    logger.error(f"載入記憶失敗 {filename}: {e}")
    
    def _save_memory(self, memory: CharacterMemory):
        """儲存記憶到檔案"""
        try:
            memories_dir = os.path.join(self.data_dir, "memories")
            filepath = os.path.join(memories_dir, f"{memory.id}.json")
            
            # 更新時間戳
            memory.updated_at = datetime.now()
            
            # 轉換為可序列化的格式
            memory_data = memory.dict()
            memory_data['created_at'] = memory.created_at.isoformat()
            memory_data['updated_at'] = memory.updated_at.isoformat()
            if memory.expires_at:
                memory_data['expires_at'] = memory.expires_at.isoformat()
            if memory.last_recalled:
                memory_data['last_recalled'] = memory.last_recalled.isoformat()
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(memory_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"儲存記憶: {memory.id}")
            
        except Exception as e:
            logger.error(f"儲存記憶失敗: {e}")
    
    def _delete_memory(self, memory_id: str):
        """刪除記憶檔案"""
        try:
            memories_dir = os.path.join(self.data_dir, "memories")
            filepath = os.path.join(memories_dir, f"{memory_id}.json")
            
            if os.path.exists(filepath):
                os.remove(filepath)
                logger.info(f"刪除記憶檔案: {memory_id}")
            
        except Exception as e:
            logger.error(f"刪除記憶檔案失敗: {e}")
    
    def extract_memories_from_dialogue(self, session: GameSession, recent_messages: int = 10) -> List[CharacterMemory]:
        """從對話中提取角色記憶"""
        if not session.dialogue_history:
            return []
        
        memories = []
        recent_dialogue = session.dialogue_history[-recent_messages:]
        
        for message in recent_dialogue:
            if not message.character_id:
                continue
            
            # 使用AI分析對話內容，提取記憶
            memory_content = self._analyze_dialogue_for_memory(message, session)
            if memory_content:
                memory = CharacterMemory(
                    id=str(uuid.uuid4()),
                    character_id=message.character_id,
                    session_id=session.id,
                    memory_type=MemoryType.DIALOGUE,
                    content=memory_content,
                    importance=self._calculate_importance(message.content),
                    emotional_impact=self._detect_emotion(message.content),
                    related_characters=self._extract_related_characters(message.content, session),
                    related_locations=[session.active_scene_id] if session.active_scene_id else [],
                    created_at=message.timestamp
                )
                
                memories.append(memory)
                self.character_memories[message.character_id].append(memory)
                self._save_memory(memory)
        
        return memories
    
    def _analyze_dialogue_for_memory(self, message: DialogueMessage, session: GameSession) -> Optional[str]:
        """分析對話內容，提取記憶"""
        try:
            # 延遲導入以避免循環依賴
            from .ai_engine import ai_engine
            
            # 建立記憶提取提示詞
            prompt = f"""請分析以下對話內容，提取對角色 {message.character_name} 來說重要的記憶信息：

對話內容：{message.content}
說話者：{message.character_name}
會話背景：{session.name}

請提取：
1. 重要的信息或事實
2. 情感狀態或反應
3. 對其他角色或事件的看法
4. 個人經歷或感受

如果沒有重要信息，請回覆"無重要信息"。
否則請簡潔地總結重要記憶：

記憶："""
            
            # 使用AI生成記憶內容
            response = ai_engine.llm(
                prompt,
                max_tokens=128,
                temperature=0.7,
                top_p=0.9,
                stop=["\n\n", "對話內容：", "說話者："]
            )
            
            memory_text = response['choices'][0]['text'].strip()
            
            # 檢查是否為無重要信息
            if "無重要信息" in memory_text or len(memory_text) < 10:
                return None
            
            return memory_text
            
        except Exception as e:
            logger.error(f"分析對話記憶失敗: {e}")
            return None
    
    def _calculate_importance(self, content: str) -> int:
        """計算記憶重要性等級"""
        # 基於內容長度和關鍵詞計算重要性
        importance = 5  # 默認中等重要性
        
        # 長度因素
        if len(content) > 100:
            importance += 1
        elif len(content) < 20:
            importance -= 1
        
        # 關鍵詞因素
        important_keywords = [
            "重要", "關鍵", "危險", "秘密", "寶藏", "魔法", "死亡", "愛情",
            "仇恨", "背叛", "榮譽", "詛咒", "預言", "命運", "真相"
        ]
        
        for keyword in important_keywords:
            if keyword in content:
                importance += 1
                break
        
        # 情感詞彙因素
        emotional_keywords = [
            "憤怒", "悲傷", "快樂", "恐懼", "驚訝", "厭惡", "信任", "懷疑"
        ]
        
        for keyword in emotional_keywords:
            if keyword in content:
                importance += 1
                break
        
        return max(1, min(10, importance))
    
    def _detect_emotion(self, content: str) -> str:
        """檢測情感狀態"""
        emotions = {
            "positive": ["快樂", "興奮", "滿足", "愛", "希望", "勇氣", "信任"],
            "negative": ["憤怒", "悲傷", "恐懼", "厭惡", "絕望", "仇恨", "懷疑"],
            "neutral": ["平靜", "好奇", "困惑", "驚訝", "無感"]
        }
        
        for emotion_type, keywords in emotions.items():
            for keyword in keywords:
                if keyword in content:
                    return emotion_type
        
        return "neutral"
    
    def _extract_related_characters(self, content: str, session: GameSession) -> List[str]:
        """提取相關角色"""
        related = []
        
        for character in session.characters:
            if character.name in content:
                related.append(character.id)
        
        return related
    
    def add_memory(self, character_id: str, session_id: str, memory_type: MemoryType, 
                   content: str, importance: int = 5, **kwargs) -> CharacterMemory:
        """手動添加記憶"""
        memory = CharacterMemory(
            id=str(uuid.uuid4()),
            character_id=character_id,
            session_id=session_id,
            memory_type=memory_type,
            content=content,
            importance=importance,
            **kwargs
        )
        
        self.character_memories[character_id].append(memory)
        self._save_memory(memory)
        
        logger.info(f"手動添加記憶: {character_id} - {memory_type}")
        return memory
    
    def get_character_memories(self, character_id: str, memory_type: Optional[MemoryType] = None,
                              min_importance: int = 1, limit: int = 50) -> List[CharacterMemory]:
        """獲取角色記憶"""
        memories = self.character_memories.get(character_id, [])
        
        # 過濾記憶類型
        if memory_type:
            memories = [m for m in memories if m.memory_type == memory_type]
        
        # 過濾重要性
        memories = [m for m in memories if m.importance >= min_importance]
        
        # 按重要性排序
        memories.sort(key=lambda x: x.importance, reverse=True)
        
        # 限制數量
        return memories[:limit]
    
    def recall_memory(self, character_id: str, context: str, limit: int = 5) -> List[CharacterMemory]:
        """根據上下文回憶相關記憶"""
        memories = self.character_memories.get(character_id, [])
        
        if not memories:
            return []
        
        # 使用AI選擇最相關的記憶
        relevant_memories = self._select_relevant_memories(memories, context, limit)
        
        # 更新回憶次數和時間
        for memory in relevant_memories:
            memory.recall_count += 1
            memory.last_recalled = datetime.now()
            self._save_memory(memory)
        
        return relevant_memories
    
    def _select_relevant_memories(self, memories: List[CharacterMemory], context: str, limit: int) -> List[CharacterMemory]:
        """選擇最相關的記憶"""
        try:
            # 延遲導入以避免循環依賴
            from .ai_engine import ai_engine
            
            # 建立記憶選擇提示詞
            memory_texts = []
            for i, memory in enumerate(memories):
                memory_texts.append(f"{i+1}. {memory.content} (重要性: {memory.importance})")
            
            prompt = f"""根據以下上下文，從記憶列表中選擇最相關的 {limit} 個記憶：

上下文：{context}

記憶列表：
{chr(10).join(memory_texts)}

請選擇最相關的記憶編號，用逗號分隔：

相關記憶編號："""
            
            # 使用AI選擇記憶
            response = ai_engine.llm(
                prompt,
                max_tokens=64,
                temperature=0.3,
                top_p=0.9,
                stop=["\n", "上下文：", "記憶列表："]
            )
            
            selected_text = response['choices'][0]['text'].strip()
            
            # 解析選擇的記憶編號
            selected_indices = []
            for part in selected_text.split(','):
                try:
                    index = int(part.strip()) - 1
                    if 0 <= index < len(memories):
                        selected_indices.append(index)
                except ValueError:
                    continue
            
            # 返回選中的記憶
            selected_memories = [memories[i] for i in selected_indices[:limit]]
            
            # 如果AI選擇失敗，按重要性返回
            if not selected_memories:
                selected_memories = sorted(memories, key=lambda x: x.importance, reverse=True)[:limit]
            
            return selected_memories
            
        except Exception as e:
            logger.error(f"選擇相關記憶失敗: {e}")
            # 回退到按重要性排序
            return sorted(memories, key=lambda x: x.importance, reverse=True)[:limit]
    
    def forget_memory(self, memory_id: str, character_id: str):
        """遺忘記憶"""
        memories = self.character_memories.get(character_id, [])
        
        for i, memory in enumerate(memories):
            if memory.id == memory_id:
                # 標記為非活躍
                memory.is_active = False
                memory.updated_at = datetime.now()
                self._save_memory(memory)
                
                logger.info(f"遺忘記憶: {memory_id}")
                break
    
    def clean_expired_memories(self, character_id: str):
        """清理過期記憶"""
        memories = self.character_memories.get(character_id, [])
        current_time = datetime.now()
        
        expired_memories = []
        for memory in memories:
            if memory.expires_at and memory.expires_at < current_time:
                expired_memories.append(memory.id)
        
        # 刪除過期記憶
        for memory_id in expired_memories:
            self._delete_memory(memory_id)
        
        # 從記憶列表中移除
        self.character_memories[character_id] = [
            m for m in memories if m.id not in expired_memories
        ]
        
        if expired_memories:
            logger.info(f"清理過期記憶: {len(expired_memories)} 個")
    
    def get_memory_statistics(self, character_id: str) -> Dict[str, Any]:
        """獲取記憶統計信息"""
        memories = self.character_memories.get(character_id, [])
        
        if not memories:
            return {
                "total_memories": 0,
                "active_memories": 0,
                "memory_types": {},
                "importance_distribution": {},
                "emotional_distribution": {}
            }
        
        # 記憶類型統計
        memory_types = defaultdict(int)
        importance_dist = defaultdict(int)
        emotional_dist = defaultdict(int)
        
        active_count = 0
        for memory in memories:
            memory_types[memory.memory_type] += 1
            importance_dist[memory.importance] += 1
            emotional_dist[memory.emotional_impact] += 1
            
            if memory.is_active:
                active_count += 1
        
        return {
            "total_memories": len(memories),
            "active_memories": active_count,
            "memory_types": dict(memory_types),
            "importance_distribution": dict(importance_dist),
            "emotional_distribution": dict(emotional_dist),
            "average_importance": sum(m.importance for m in memories) / len(memories),
            "most_recalled": max(memories, key=lambda x: x.recall_count).content if memories else None
        }

# 全域記憶管理器實例
memory_manager = MemoryManager()
