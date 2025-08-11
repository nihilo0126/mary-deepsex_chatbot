"""
AI對話引擎
整合DeepSex模型進行TRPG對話生成
支持GPU加速
"""

import os
import json
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

try:
    from llama_cpp import Llama
except ImportError:
    Llama = None

try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

from .models import (
    Character, Scene, Event, DialogueMessage, 
    GameSession, MemorySummary, ChatRequest, ChatResponse
)
# 延遲導入以避免循環依賴
# from .memory_manager import memory_manager

# 設定日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DeepSexAIEngine:
    """DeepSex AI對話引擎 - 支持GPU加速"""
    
    def __init__(self, model_path: str = None):
        self.model_path = model_path or "models/Tifa-DeepsexV2-7b-0218-Q8.gguf"
        self.llm = None
        self.is_initialized = False
        self.gpu_available = False
        self.gpu_info = {}
        
        # 檢測GPU狀態
        self._detect_gpu()
        
        # 初始化模型
        self._initialize_model()
    
    def _detect_gpu(self):
        """檢測GPU可用性"""
        self.gpu_available = False
        self.gpu_info = {}
        
        # 檢查CUDA環境變量
        cuda_visible_devices = os.getenv('CUDA_VISIBLE_DEVICES')
        if cuda_visible_devices is not None:
            logger.info(f"CUDA_VISIBLE_DEVICES: {cuda_visible_devices}")
        
        # 檢查PyTorch CUDA
        if TORCH_AVAILABLE and torch.cuda.is_available():
            self.gpu_available = True
            gpu_count = torch.cuda.device_count()
            self.gpu_info['torch_cuda'] = True
            self.gpu_info['gpu_count'] = gpu_count
            
            logger.info(f"PyTorch CUDA 可用，檢測到 {gpu_count} 個GPU")
            
            for i in range(gpu_count):
                gpu_name = torch.cuda.get_device_name(i)
                gpu_memory = torch.cuda.get_device_properties(i).total_memory / (1024**3)
                logger.info(f"GPU {i}: {gpu_name} ({gpu_memory:.1f} GB)")
                self.gpu_info[f'gpu_{i}_name'] = gpu_name
                self.gpu_info[f'gpu_{i}_memory'] = gpu_memory
        else:
            logger.info("PyTorch CUDA 不可用")
        
        # 檢查llama-cpp-python的CUDA支持
        if Llama is not None:
            try:
                # 嘗試創建一個小的測試模型來檢測CUDA支持
                test_llm = Llama(
                    model_path=self.model_path,
                    n_ctx=512,
                    n_threads=1,
                    n_gpu_layers=1,
                    verbose=False
                )
                test_llm = None  # 釋放資源
                self.gpu_info['llama_cuda'] = True
                logger.info("llama-cpp-python CUDA 支持檢測成功")
            except Exception as e:
                logger.warning(f"llama-cpp-python CUDA 支持檢測失敗: {e}")
                self.gpu_info['llama_cuda'] = False
        else:
            self.gpu_info['llama_cuda'] = False
    
    def _get_gpu_config(self):
        """獲取GPU配置參數"""
        # 從環境變量讀取配置
        n_gpu_layers = int(os.getenv('LLAMA_GPU_LAYERS', '0'))
        n_ctx = int(os.getenv('LLAMA_CONTEXT_LENGTH', '4096'))
        n_threads = int(os.getenv('LLAMA_THREADS', '4'))
        n_batch = int(os.getenv('LLAMA_BATCH_SIZE', '512'))
        
        # 如果沒有指定GPU層數，自動檢測
        if n_gpu_layers == 0 and self.gpu_info.get('llama_cuda', False):
            # 根據模型大小和GPU內存自動調整
            if self.gpu_info.get('gpu_0_memory', 0) >= 8:  # 8GB以上
                n_gpu_layers = 35  # 7B模型的大部分層
                n_batch = 1024
            elif self.gpu_info.get('gpu_0_memory', 0) >= 6:  # 6GB以上
                n_gpu_layers = 25
                n_batch = 512
            else:  # 較小GPU
                n_gpu_layers = 15
                n_batch = 256
            
            logger.info(f"自動配置GPU參數: n_gpu_layers={n_gpu_layers}, n_batch={n_batch}")
        
        return {
            'n_gpu_layers': n_gpu_layers,
            'n_ctx': n_ctx,
            'n_threads': n_threads,
            'n_batch': n_batch
        }
    
    def _initialize_model(self):
        """初始化DeepSex模型"""
        try:
            if not os.path.exists(self.model_path):
                logger.error(f"模型文件不存在: {self.model_path}")
                return
            
            if Llama is None:
                logger.error("llama-cpp-python未安裝，無法使用本地模型")
                return
            
            # 獲取GPU配置
            gpu_config = self._get_gpu_config()
            
            logger.info(f"正在載入模型: {self.model_path}")
            logger.info(f"GPU配置: {gpu_config}")
            
            # 創建模型實例
            self.llm = Llama(
                model_path=self.model_path,
                n_ctx=gpu_config['n_ctx'],
                n_threads=gpu_config['n_threads'],
                n_gpu_layers=gpu_config['n_gpu_layers'],
                n_batch=gpu_config['n_batch'],
                verbose=False
            )
            
            self.is_initialized = True
            
            if gpu_config['n_gpu_layers'] > 0:
                logger.info(f"✅ 模型載入成功 (GPU加速模式，{gpu_config['n_gpu_layers']} 層使用GPU)")
            else:
                logger.info("✅ 模型載入成功 (CPU模式)")
            
        except Exception as e:
            logger.error(f"模型初始化失敗: {e}")
            self.is_initialized = False
            
            # 如果GPU模式失敗，嘗試CPU模式
            if gpu_config['n_gpu_layers'] > 0:
                logger.info("GPU模式失敗，嘗試CPU模式...")
                try:
                    self.llm = Llama(
                        model_path=self.model_path,
                        n_ctx=gpu_config['n_ctx'],
                        n_threads=gpu_config['n_threads'],
                        n_gpu_layers=0,
                        verbose=False
                    )
                    self.is_initialized = True
                    logger.info("✅ 模型載入成功 (CPU模式)")
                except Exception as cpu_error:
                    logger.error(f"CPU模式也失敗: {cpu_error}")
                    self.is_initialized = False
    
    def _build_system_prompt(self, session: GameSession) -> str:
        """建立系統提示詞"""
        prompt = f"""你是一個專業的TRPG遊戲主持人(GM)，負責管理遊戲世界和角色互動。

遊戲設定：
- 會話名稱：{session.name}
- 會話描述：{session.description}

參與角色：
"""
        
        for char in session.characters:
            prompt += f"""
角色：{char.name}
職業：{char.class_type.value}
等級：{char.level}
背景：{char.background}
性格：{char.personality}
外觀：{char.appearance}
裝備：{', '.join(char.equipment)}
技能：{', '.join(char.skills)}
"""
        
        if session.current_scene:
            prompt += f"""
當前場景：{session.current_scene.name}
場景描述：{session.current_scene.description}
地理位置：{session.current_scene.location}
時間背景：{session.current_scene.time_period}
氛圍：{session.current_scene.atmosphere}
"""
        
        prompt += """
請根據以上設定，以GM的身份回應玩家的行動和對話。回應應該：
1. 符合角色設定和世界觀
2. 提供豐富的環境描述
3. 推動劇情發展
4. 保持遊戲的趣味性和挑戰性
5. 回應要自然、生動，符合TRPG的風格

請開始你的回應："""
        
        return prompt
    
    def _build_context_prompt(self, session: GameSession, recent_messages: int = 10) -> str:
        """建立上下文提示詞"""
        if not session.dialogue_history:
            return ""
        
        # 獲取最近的對話
        recent_dialogue = session.dialogue_history[-recent_messages:]
        
        prompt = "\n最近的對話：\n"
        for msg in recent_dialogue:
            prompt += f"{msg.character_name}: {msg.content}\n"
        
        # 添加角色記憶信息
        if hasattr(session, 'characters') and session.characters:
            prompt += "\n角色記憶信息：\n"
            for character in session.characters:
                # 獲取角色的相關記憶
                try:
                    # 延遲導入以避免循環依賴
                    from .memory_manager import memory_manager
                    memories = memory_manager.get_character_memories(
                        character.id, limit=3, min_importance=6
                    )
                    if memories:
                        prompt += f"{character.name}的重要記憶：\n"
                        for memory in memories:
                            prompt += f"- {memory.content}\n"
                except Exception as e:
                    logger.warning(f"獲取角色 {character.name} 記憶失敗: {e}")
        
        return prompt
    
    def _build_memory_summary_prompt(self, session: GameSession) -> str:
        """建立記憶摘要提示詞"""
        if not session.dialogue_history:
            return ""
        
        # 獲取所有對話
        all_dialogue = session.dialogue_history
        
        prompt = f"""請總結以下TRPG遊戲會話的關鍵內容：

會話名稱：{session.name}
參與角色：{', '.join([char.name for char in session.characters])}

對話內容：
"""
        
        for msg in all_dialogue:
            prompt += f"{msg.character_name}: {msg.content}\n"
        
        prompt += """
請提供：
1. 簡要的劇情摘要
2. 關鍵事件和轉折點
3. 角色關係發展
4. 重要的環境和物品資訊
5. 遊戲進展狀態

摘要："""
        
        return prompt
    
    def generate_response(self, request: ChatRequest, session: GameSession) -> ChatResponse:
        """生成AI回應"""
        if not self.is_initialized:
            return ChatResponse(
                message="抱歉，AI模型尚未初始化完成，請稍後再試。",
                character_name="系統",
                context={"error": "model_not_initialized"}
            )
        
        try:
            # 建立完整的提示詞
            system_prompt = self._build_system_prompt(session)
            context_prompt = self._build_context_prompt(session)
            
            # 如果有指定角色，添加角色記憶
            character_memory_prompt = ""
            if request.character_id:
                character_memory_prompt = self._build_character_memory_prompt(request.character_id, session)
            
            full_prompt = f"{system_prompt}{context_prompt}{character_memory_prompt}\n\n玩家: {request.message}\n\nGM: "
            
            # 生成回應
            response = self.llm(
                full_prompt,
                max_tokens=512,
                temperature=0.8,
                top_p=0.9,
                stop=["\n\n", "玩家:", "GM:"]
            )
            
            ai_response = response['choices'][0]['text'].strip()
            
            # 建立回應物件
            chat_response = ChatResponse(
                message=ai_response,
                character_name="遊戲主持人",
                context={
                    "session_id": session.id,
                    "character_id": request.character_id,
                    "prompt_length": len(full_prompt),
                    "response_tokens": len(ai_response.split()),
                    "used_memories": bool(character_memory_prompt)
                }
            )
            
            return chat_response
            
        except Exception as e:
            logger.error(f"生成回應時發生錯誤: {e}")
            return ChatResponse(
                message="抱歉，生成回應時發生錯誤，請稍後再試。",
                character_name="系統",
                context={"error": str(e)}
            )
    
    def _build_character_memory_prompt(self, character_id: str, session: GameSession) -> str:
        """建立角色記憶提示詞"""
        try:
            # 延遲導入以避免循環依賴
            from .memory_manager import memory_manager
            
            # 獲取角色的重要記憶
            memories = memory_manager.get_character_memories(
                character_id, limit=5, min_importance=5
            )
            
            if not memories:
                return ""
            
            # 找到角色名稱
            character_name = "未知角色"
            for char in session.characters:
                if char.id == character_id:
                    character_name = char.name
                    break
            
            prompt = f"\n{character_name}的個人記憶：\n"
            for memory in memories:
                prompt += f"- {memory.content} (重要性: {memory.importance})\n"
            
            prompt += f"\n請基於{character_name}的這些記憶和性格特點來回應，讓回應更符合角色的個性和經歷。\n"
            
            return prompt
            
        except Exception as e:
            logger.warning(f"建立角色記憶提示詞失敗: {e}")
            return ""
    
    def generate_memory_summary(self, session: GameSession) -> MemorySummary:
        """生成記憶摘要"""
        if not self.is_initialized:
            return None
        
        try:
            summary_prompt = self._build_memory_summary_prompt(session)
            
            response = self.llm(
                summary_prompt,
                max_tokens=256,
                temperature=0.7,
                top_p=0.9
            )
            
            summary_text = response['choices'][0]['text'].strip()
            
            # 建立摘要物件
            memory_summary = MemorySummary(
                id=str(uuid.uuid4()),
                session_id=session.id,
                summary_text=summary_text,
                key_points=[],  # 可以進一步解析摘要提取關鍵點
                characters_mentioned=[char.name for char in session.characters],
                events_mentioned=[event.title for event in session.events],
                start_message_id=session.dialogue_history[0].id if session.dialogue_history else "",
                end_message_id=session.dialogue_history[-1].id if session.dialogue_history else "",
                message_count=len(session.dialogue_history)
            )
            
            return memory_summary
            
        except Exception as e:
            logger.error(f"生成記憶摘要時發生錯誤: {e}")
            return None
    
    def generate_character_memory_summary(self, character_id: str, session: GameSession) -> str:
        """為特定角色生成記憶摘要"""
        if not self.is_initialized:
            return None
        
        try:
            # 獲取角色的對話歷史
            character_messages = [
                msg for msg in session.dialogue_history 
                if msg.character_id == character_id
            ]
            
            if not character_messages:
                return None
            
            # 找到角色名稱
            character_name = "未知角色"
            for char in session.characters:
                if char.id == character_id:
                    character_name = char.name
                    break
            
            # 建立角色記憶摘要提示詞
            prompt = f"""請為角色 {character_name} 總結他在這個TRPG會話中的重要經歷和記憶：

會話名稱：{session.name}
角色名稱：{character_name}

{character_name}的對話內容：
"""
            
            for msg in character_messages:
                prompt += f"{msg.content}\n"
            
            prompt += f"""
請總結 {character_name} 在這個會話中：
1. 重要的經歷和感受
2. 對其他角色或事件的看法
3. 個人的成長或變化
4. 值得記住的關鍵時刻

總結："""
            
            # 生成摘要
            response = self.llm(
                prompt,
                max_tokens=200,
                temperature=0.7,
                top_p=0.9
            )
            
            summary = response['choices'][0]['text'].strip()
            return summary
            
        except Exception as e:
            logger.error(f"生成角色記憶摘要失敗: {e}")
            return None
    
    def get_model_status(self) -> Dict[str, Any]:
        """獲取模型狀態"""
        return {
            "status": "ready" if self.is_initialized else "loading",
            "model_name": os.path.basename(self.model_path) if self.model_path else "Unknown",
            "load_time": "已載入" if self.is_initialized else "載入中",
            "is_initialized": self.is_initialized,
            "model_path": self.model_path,
            "model_exists": os.path.exists(self.model_path) if self.model_path else False,
            "llama_cpp_available": Llama is not None,
            "gpu_available": self.gpu_available,
            "gpu_info": self.gpu_info
        }

# 全域AI引擎實例
ai_engine = DeepSexAIEngine()
