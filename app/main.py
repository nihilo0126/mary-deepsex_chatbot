"""
DeepSex TRPG System - FastAPI 主應用
"""

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import os
from pathlib import Path

from .api import api_router
from .database import engine, Base

# 創建 FastAPI 應用
app = FastAPI(
    title="DeepSex TRPG System",
    description="基於 DeepSex 模型的桌上角色扮演遊戲聊天機器人系統",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 添加 CORS 中間件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生產環境中應該限制為特定域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 創建資料庫表
@app.on_event("startup")
async def startup_event():
    """應用啟動時執行"""
    print("🚀 DeepSex TRPG System 啟動中...")
    
    # 創建資料庫表
    Base.metadata.create_all(bind=engine)
    print("✅ 資料庫表創建完成")
    
    # 檢查模型檔案
    model_path = Path("models/Tifa-DeepsexV2-7b-0218-Q8.gguf")
    if model_path.exists():
        size_mb = model_path.stat().st_size / (1024 * 1024)
        print(f"✅ 模型檔案檢查通過: {size_mb:.1f} MB")
    else:
        print("⚠️  警告：模型檔案不存在，AI 功能可能無法正常工作")
    
    print("🎮 系統啟動完成！")

@app.on_event("shutdown")
async def shutdown_event():
    """應用關閉時執行"""
    print("👋 DeepSex TRPG System 正在關閉...")

# 掛載靜態檔案
app.mount("/static", StaticFiles(directory="static"), name="static")

# 創建模板引擎
templates = Jinja2Templates(directory="templates")

# 包含 API 路由
app.include_router(api_router, prefix="/api")

# 根路由 - 主頁面
@app.get("/")
async def root(request: Request):
    """主頁面"""
    return templates.TemplateResponse("index.html", {"request": request})

# 健康檢查端點
@app.get("/health")
async def health_check():
    """健康檢查"""
    return {
        "status": "healthy",
        "service": "DeepSex TRPG System",
        "version": "1.0.0"
    }

# 錯誤處理
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """404 錯誤處理"""
    return templates.TemplateResponse(
        "index.html", 
        {"request": request}, 
        status_code=404
    )

@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    """500 錯誤處理"""
    return {
        "error": "內部服務器錯誤",
        "detail": str(exc) if os.getenv("DEBUG", "false").lower() == "true" else "請稍後再試"
    }

if __name__ == "__main__":
    import uvicorn
    
    # 開發環境配置
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
