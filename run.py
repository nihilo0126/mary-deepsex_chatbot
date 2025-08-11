#!/usr/bin/env python3
"""
DeepSex TRPG System 啟動腳本
"""

import uvicorn
import os
import sys
from pathlib import Path

def main():
    """主函數"""
    print("🎮 DeepSex TRPG System 啟動中...")
    
    # 檢查模型檔案
    model_path = Path("models/Tifa-DeepsexV2-7b-0218-Q8.gguf")
    if not model_path.exists():
        print("❌ 錯誤：找不到模型檔案")
        print(f"   請確保 {model_path} 存在")
        print("   或將您的模型檔案放在 models/ 目錄中")
        sys.exit(1)
    
    print(f"✅ 模型檔案檢查通過：{model_path}")
    
    # 檢查依賴
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import pydantic
        print("✅ 依賴套件檢查通過")
    except ImportError as e:
        print(f"❌ 錯誤：缺少依賴套件 {e}")
        print("   請執行：pip install -r requirements.txt")
        sys.exit(1)
    
    # 配置參數
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("DEBUG", "true").lower() == "true"
    
    print(f"🚀 啟動服務器...")
    print(f"   主機：{host}")
    print(f"   端口：{port}")
    print(f"   重載：{reload}")
    print(f"   訪問：http://localhost:{port}")
    print(f"   API 文檔：http://localhost:{port}/docs")
    print("\n按 Ctrl+C 停止服務")
    
    try:
        # 啟動服務器
        uvicorn.run(
            "app.main:app",
            host=host,
            port=port,
            reload=reload,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 服務已停止")
    except Exception as e:
        print(f"❌ 啟動失敗：{e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
