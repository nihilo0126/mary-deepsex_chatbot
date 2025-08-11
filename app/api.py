"""
TRPG系統API路由
提供所有功能的HTTP接口
"""

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import JSONResponse
from typing import List, Dict, Any, Optional
import uuid

from .models import (
    Character, Scene, Event, DialogueMessage, 
    GameSession, MemorySummary, ChatRequest, ChatResponse,
    CharacterClass
)
from .session_manager import session_manager
from .ai_engine import ai_engine

# 建立API路由器
api_router = APIRouter(tags=["TRPG API"])

# ==================== 會話管理 ====================

@api_router.post("/sessions", response_model=GameSession)
async def create_session(request: dict):
    """創建新的遊戲會話"""
    try:
        name = request.get("name", "")
        description = request.get("description", "")
        
        if not name:
            raise HTTPException(status_code=400, detail="會話名稱不能為空")
            
        session = session_manager.create_session(name, description)
        return session
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"創建會話失敗: {str(e)}")

@api_router.get("/sessions", response_model=List[Dict[str, Any]])
async def list_sessions():
    """列出所有會話"""
    try:
        return session_manager.list_sessions()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"獲取會話列表失敗: {str(e)}")

@api_router.get("/sessions/{session_id}", response_model=GameSession)
async def get_session(session_id: str):
    """獲取特定會話"""
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="會話不存在")
    return session

@api_router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """刪除會話"""
    try:
        success = session_manager.delete_session(session_id)
        if not success:
            raise HTTPException(status_code=404, detail="會話不存在")
        return {"message": "會話刪除成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"刪除會話失敗: {str(e)}")

@api_router.get("/sessions/{session_id}/export")
async def export_session(session_id: str, format: str = "json"):
    """匯出會話資料"""
    try:
        data = session_manager.export_session(session_id, format)
        if not data:
            raise HTTPException(status_code=404, detail="會話不存在或匯出失敗")
        
        return JSONResponse(
            content=data,
            media_type="application/json" if format == "json" else "text/plain"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"匯出會話失敗: {str(e)}")

# ==================== 角色管理 ====================

@api_router.post("/sessions/{session_id}/characters", response_model=Character)
async def add_character(session_id: str, character: Character):
    """添加角色到會話"""
    try:
        # 生成角色ID
        character.id = str(uuid.uuid4())
        
        success = session_manager.add_character(session_id, character)
        if not success:
            raise HTTPException(status_code=400, detail="添加角色失敗")
        
        return character
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"添加角色失敗: {str(e)}")

@api_router.get("/sessions/{session_id}/characters", response_model=List[Character])
async def get_session_characters(session_id: str):
    """獲取會話中的所有角色"""
    print(f"API: 獲取會話 {session_id} 的角色")
    
    session = session_manager.get_session(session_id)
    if not session:
        print(f"API: 會話 {session_id} 不存在")
        raise HTTPException(status_code=404, detail="會話不存在")
    
    print(f"API: 會話 {session.name} 找到，角色數量: {len(session.characters)}")
    for i, char in enumerate(session.characters):
        print(f"API: 角色 {i+1}: {char.name} (ID: {char.id})")
    
    return session.characters

@api_router.get("/character-classes")
async def get_character_classes():
    """獲取可用的角色職業類型"""
    return [{"value": cls.value, "name": cls.name} for cls in CharacterClass]

# ==================== 角色記憶管理 ====================

@api_router.get("/characters/{character_id}/memories")
async def get_character_memories(character_id: str, memory_type: str = None, min_importance: int = 1):
    """獲取角色記憶"""
    try:
        from .session_manager import get_character_memories
        memories = get_character_memories(character_id, memory_type, min_importance)
        return memories
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"獲取角色記憶失敗: {str(e)}")

@api_router.post("/characters/{character_id}/memories/recall")
async def recall_character_memories(character_id: str, context: str, limit: int = 5):
    """回憶角色記憶"""
    try:
        from .session_manager import recall_character_memories
        memories = recall_character_memories(character_id, context, limit)
        return {"memories": memories, "context": context}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"回憶角色記憶失敗: {str(e)}")

@api_router.post("/characters/{character_id}/memories")
async def add_character_memory(character_id: str, request: dict):
    """添加角色記憶"""
    try:
        from .session_manager import add_character_memory
        session_id = request.get("session_id")
        memory_type = request.get("memory_type")
        content = request.get("content")
        importance = request.get("importance", 5)
        
        if not all([session_id, memory_type, content]):
            raise HTTPException(status_code=400, detail="缺少必要參數")
        
        memory = add_character_memory(character_id, session_id, memory_type, content, importance)
        return memory
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"添加角色記憶失敗: {str(e)}")

@api_router.get("/characters/{character_id}/memories/statistics")
async def get_memory_statistics(character_id: str):
    """獲取角色記憶統計信息"""
    try:
        from .session_manager import get_memory_statistics
        stats = get_memory_statistics(character_id)
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"獲取記憶統計失敗: {str(e)}")

@api_router.delete("/characters/{character_id}/memories/{memory_id}")
async def forget_character_memory(character_id: str, memory_id: str):
    """遺忘角色記憶"""
    try:
        from .session_manager import forget_character_memory
        success = forget_character_memory(memory_id, character_id)
        if not success:
            raise HTTPException(status_code=400, detail="遺忘記憶失敗")
        
        return {"message": "記憶遺忘成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"遺忘記憶失敗: {str(e)}")

@api_router.post("/characters/{character_id}/memories/summary")
async def generate_character_memory_summary(character_id: str, request: dict):
    """為角色生成記憶摘要"""
    try:
        from .session_manager import generate_character_memory_summary
        session_id = request.get("session_id")
        
        if not session_id:
            raise HTTPException(status_code=400, detail="缺少會話ID")
        
        summary = generate_character_memory_summary(session_id, character_id)
        if not summary:
            raise HTTPException(status_code=400, detail="生成記憶摘要失敗")
        
        return {"summary": summary, "character_id": character_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成記憶摘要失敗: {str(e)}")

# ==================== 場景管理 ====================

@api_router.post("/sessions/{session_id}/scenes", response_model=Scene)
async def set_scene(session_id: str, scene: Scene):
    """設定會話場景（創建或更新）"""
    try:
        success = session_manager.set_scene(session_id, scene)
        if not success:
            raise HTTPException(status_code=400, detail="設定場景失敗")
        
        return scene
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"設定場景失敗: {str(e)}")

@api_router.get("/sessions/{session_id}/scenes", response_model=List[Scene])
async def get_session_scenes(session_id: str):
    """獲取會話的所有場景"""
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="會話不存在")
    
    return session_manager.list_scenes(session_id)

@api_router.get("/sessions/{session_id}/scenes/active", response_model=Optional[Scene])
async def get_active_scene(session_id: str):
    """獲取會話的當前活動場景"""
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="會話不存在")
    
    return session_manager.get_active_scene(session_id)

@api_router.put("/sessions/{session_id}/scenes/{scene_id}/activate")
async def activate_scene(session_id: str, scene_id: str):
    """設定指定場景為活動場景"""
    try:
        success = session_manager.set_active_scene(session_id, scene_id)
        if not success:
            raise HTTPException(status_code=400, detail="設定活動場景失敗")
        
        return {"message": "活動場景設定成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"設定活動場景失敗: {str(e)}")

@api_router.delete("/sessions/{session_id}/scenes/{scene_id}")
async def delete_session_scene(session_id: str, scene_id: str):
    """刪除指定場景"""
    try:
        success = session_manager.delete_scene(session_id, scene_id)
        if not success:
            raise HTTPException(status_code=400, detail="刪除場景失敗")
        
        return {"message": "場景刪除成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"刪除場景失敗: {str(e)}")

# ==================== 事件管理 ====================

@api_router.post("/sessions/{session_id}/events", response_model=Event)
async def add_event(session_id: str, event: Event):
    """添加事件到會話"""
    try:
        # 生成事件ID
        event.id = str(uuid.uuid4())
        
        success = session_manager.add_event(session_id, event)
        if not success:
            raise HTTPException(status_code=400, detail="添加事件失敗")
        
        return event
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"添加事件失敗: {str(e)}")

@api_router.get("/sessions/{session_id}/events", response_model=List[Event])
async def get_session_events(session_id: str):
    """獲取會話中的所有事件"""
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="會話不存在")
    
    return session.events

# ==================== 對話管理 ====================

@api_router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """處理聊天請求"""
    try:
        response = session_manager.process_chat(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"處理聊天失敗: {str(e)}")

@api_router.get("/sessions/{session_id}/dialogue", response_model=List[DialogueMessage])
async def get_dialogue_history(session_id: str, limit: int = 50):
    """獲取對話歷史"""
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="會話不存在")
    
    # 限制返回的訊息數量
    if limit > 0:
        return session.dialogue_history[-limit:]
    
    return session.dialogue_history

# ==================== 記憶摘要 ====================

@api_router.get("/sessions/{session_id}/summaries", response_model=List[MemorySummary])
async def get_memory_summaries(session_id: str):
    """獲取會話的記憶摘要"""
    try:
        summaries = session_manager.get_memory_summaries(session_id)
        return summaries
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"獲取記憶摘要失敗: {str(e)}")

@api_router.post("/sessions/{session_id}/summaries")
async def generate_memory_summary(session_id: str):
    """手動生成記憶摘要"""
    try:
        session = session_manager.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="會話不存在")
        
        summary = ai_engine.generate_memory_summary(session)
        if not summary:
            raise HTTPException(status_code=500, detail="生成記憶摘要失敗")
        
        # 儲存摘要
        if session_id not in session_manager.memory_summaries:
            session_manager.memory_summaries[session_id] = []
        session_manager.memory_summaries[session_id].append(summary)
        session_manager._save_memory_summary(summary)
        
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成記憶摘要失敗: {str(e)}")

# ==================== 系統狀態 ====================

@api_router.get("/status")
async def get_system_status():
    """獲取系統狀態"""
    try:
        # 獲取AI模型狀態
        model_status = ai_engine.get_model_status()
        
        # 獲取會話統計
        session_count = len(session_manager.sessions)
        active_sessions = sum(1 for s in session_manager.sessions.values() if s.is_active)
        
        # 獲取記憶摘要統計
        total_summaries = sum(len(summaries) for summaries in session_manager.memory_summaries.values())
        
        return {
            "system": "DeepSex TRPG Chatbot System",
            "version": "1.0.0",
            "status": "running",
            "ai_model": model_status,
            "statistics": {
                "total_sessions": session_count,
                "active_sessions": active_sessions,
                "total_memory_summaries": total_summaries
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"獲取系統狀態失敗: {str(e)}")

@api_router.get("/health")
async def health_check():
    """健康檢查"""
    return {
        "status": "healthy",
        "message": "DeepSex TRPG System is running",
        "timestamp": str(uuid.uuid4())
    }
