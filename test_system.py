#!/usr/bin/env python3
"""
DeepSex TRPG System 測試腳本
"""

import sys
import os
import traceback
from pathlib import Path

def test_imports():
    """測試模組導入"""
    print("🔍 測試模組導入...")

    try:
        import fastapi
        print("✅ FastAPI 導入成功")
    except ImportError as e:
        print("❌ FastAPI 導入失敗")
        print("錯誤詳情:")
        traceback.print_exc()
        return False

    try:
        import uvicorn
        print("✅ Uvicorn 導入成功")
    except ImportError as e:
        print("❌ Uvicorn 導入失敗")
        print("錯誤詳情:")
        traceback.print_exc()
        return False

    try:
        import sqlalchemy
        print("✅ SQLAlchemy 導入成功")
        print(f"   SQLAlchemy 版本: {sqlalchemy.__version__}")
    except ImportError as e:
        print("❌ SQLAlchemy 導入失敗")
        print("錯誤詳情:")
        traceback.print_exc()
        return False

    try:
        import pydantic
        print("✅ Pydantic 導入成功")
        print(f"   Pydantic 版本: {pydantic.__version__}")
    except ImportError as e:
        print("❌ Pydantic 導入失敗")
        print("錯誤詳情:")
        traceback.print_exc()
        return False

    return True

def test_app_modules():
    """測試應用模組"""
    print("\n🔍 測試應用模組...")

    try:
        from app import models
        print("✅ 資料模型模組導入成功")
    except ImportError as e:
        print(f"❌ 資料模型模組導入失敗: {e}")
        return False

    try:
        from app import database
        print("✅ 資料庫模組導入成功")
    except ImportError as e:
        print(f"❌ 資料庫模組導入失敗: {e}")
        return False

    try:
        from app import ai_engine
        print("✅ AI 引擎模組導入成功")
    except ImportError as e:
        print(f"❌ AI 引擎模組導入失敗: {e}")
        return False

    try:
        from app import api
        print("✅ API 模組導入成功")
    except ImportError as e:
        print(f"❌ API 模組導入失敗: {e}")
        return False

    return True

def test_file_structure():
    """測試檔案結構"""
    print("\n🔍 測試檔案結構...")

    required_files = [
        "app/__init__.py",
        "app/models.py",
        "app/database.py",
        "app/ai_engine.py",
        "app/api.py",
        "templates/index.html",
        "static/css/style.css",
        "static/js/app.js",
        "requirements.txt",
        "README.md",
        "run.py"
    ]

    all_exist = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - 檔案不存在")
            all_exist = False

    return all_exist

def test_model_file():
    """測試模型檔案"""
    print("\n🔍 測試模型檔案...")

    model_path = Path("models/Tifa-DeepsexV2-7b-0218-Q8.gguf")
    if model_path.exists():
        size_mb = model_path.stat().st_size / (1024 * 1024)
        print(f"✅ 模型檔案存在: {model_path}")
        print(f"   檔案大小: {size_mb:.1f} MB")
        return True
    else:
        print(f"❌ 模型檔案不存在: {model_path}")
        print("   請確保模型檔案已放置在 models/ 目錄中")
        return False

def test_requirements():
    """測試依賴套件"""
    print("\n🔍 測試依賴套件...")

    try:
        with open("requirements.txt", "r", encoding="utf-8") as f:
            requirements = f.read().strip().split("\n")

        print(f"✅ 找到 {len(requirements)} 個依賴套件")
        for req in requirements:
            if req.strip() and not req.startswith("#"):
                print(f"   - {req}")

        return True
    except FileNotFoundError:
        print("❌ requirements.txt 檔案不存在")
        return False
    except Exception as e:
        print(f"❌ 讀取 requirements.txt 失敗: {e}")
        return False

def main():
    """主測試函數"""
    print("🎮 DeepSex TRPG System 系統測試")
    print("=" * 50)

    tests = [
        ("依賴套件導入", test_imports),
        ("應用模組", test_app_modules),
        ("檔案結構", test_file_structure),
        ("模型檔案", test_model_file),
        ("依賴配置", test_requirements)
    ]

    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} 測試異常: {e}")
            results.append((test_name, False))

    # 總結測試結果
    print("\n" + "=" * 50)
    print("📊 測試結果總結")
    print("=" * 50)

    passed = 0
    total = len(results)

    for test_name, result in results:
        status = "✅ 通過" if result else "❌ 失敗"
        print(f"{test_name}: {status}")
        if result:
            passed += 1

    print(f"\n總計: {passed}/{total} 項測試通過")

    if passed == total:
        print("\n🎉 所有測試通過！系統準備就緒")
        print("   您可以執行以下命令啟動系統：")
        print("   python run.py")
    else:
        print(f"\n⚠️  有 {total - passed} 項測試失敗")
        print("   請檢查上述錯誤並修復後重試")

    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
