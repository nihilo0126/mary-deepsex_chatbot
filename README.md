# DeepSex TRPG System

一個基於 DeepSex 模型的桌上角色扮演遊戲（TRPG）聊天機器人系統，提供圖形化網頁介面和完整的 TRPG 功能。

## 功能特色

- 🎮 **完整的 TRPG 功能**：角色管理、場景設定、事件記錄
- 💬 **智能對話系統**：基於 DeepSex 模型的自然語言對話
- 🧠 **記憶摘要系統**：自動總結對話歷史，提升上下文理解
- 📱 **響應式設計**：支援桌面和移動設備
- 🎨 **現代化 UI**：使用 Bootstrap 5 的美觀介面
- 🔧 **模組化架構**：易於擴展和維護

## 系統架構

```
DeepSex TRPG System
├── 後端 API (FastAPI)
│   ├── 會話管理
│   ├── 角色管理
│   ├── 場景管理
│   ├── 聊天引擎
│   └── 記憶摘要
├── 前端介面 (HTML/CSS/JavaScript)
│   ├── 會話列表
│   ├── 角色面板
│   ├── 場景資訊
│   ├── 聊天介面
│   └── 記憶摘要
└── AI 模型 (DeepSex)
    └── 對話生成引擎
```

## 安裝需求

### 系統需求
- Python 3.8+
- 8GB+ RAM (推薦 16GB+)
- 支援 CUDA 的 GPU (可選，用於加速推理)

### 依賴套件
- FastAPI
- Uvicorn
- SQLAlchemy
- Pydantic
- DeepSex 模型檔案

## 快速開始

### 1. 環境設置

```bash
# 克隆專案
git clone <repository-url>
cd maryweb

# 創建虛擬環境
python -m venv venv

# 啟動虛擬環境
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# 安裝依賴
pip install -r requirements.txt
```

### 2. 模型準備

確保 `models/` 目錄中包含 DeepSex 模型檔案：
```
models/
└── Tifa-DeepsexV2-7b-0218-Q8.gguf
```

### 3. 啟動應用

```bash
# 啟動後端服務
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 或使用專案腳本
python run.py
```

### 4. 訪問應用

打開瀏覽器訪問：http://localhost:8000

## 使用說明

### 創建新會話
1. 點擊「新建會話」按鈕
2. 輸入會話名稱和描述
3. 點擊「創建」完成

### 添加角色
1. 選擇一個會話
2. 點擊「添加角色」按鈕
3. 填寫角色資訊（名稱、職業、等級等）
4. 點擊「創建」完成

### 設定場景
1. 選擇一個會話
2. 點擊「編輯場景」按鈕
3. 填寫場景資訊（名稱、描述、位置、時間等）
4. 點擊「儲存」完成

### 開始對話
1. 選擇會話、角色和場景
2. 在聊天輸入框中輸入訊息
3. 按 Enter 或點擊「發送」按鈕
4. AI 將根據上下文生成回應

## API 文檔

啟動服務後，可訪問以下 API 端點：

- **會話管理**：`/api/sessions`
- **角色管理**：`/api/sessions/{session_id}/characters`
- **場景管理**：`/api/sessions/{session_id}/scenes`
- **聊天功能**：`/api/sessions/{session_id}/chat`
- **記憶摘要**：`/api/sessions/{session_id}/summaries`

詳細 API 文檔請訪問：http://localhost:8000/docs

## 配置選項

### 環境變數

創建 `.env` 檔案來配置應用：

```env
# 資料庫配置
DATABASE_URL=sqlite:///./trpg.db

# 模型配置
MODEL_PATH=models/Tifa-DeepsexV2-7b-0218-Q8.gguf
MODEL_TYPE=llama
MAX_TOKENS=2048
TEMPERATURE=0.7

# 服務配置
HOST=0.0.0.0
PORT=8000
DEBUG=true

# 記憶配置
SUMMARY_INTERVAL=10
MAX_SUMMARY_LENGTH=500
```

### 模型參數調整

在 `app/ai_engine.py` 中調整模型參數：

```python
# 調整生成參數
generation_config = {
    "max_new_tokens": 2048,
    "temperature": 0.7,
    "top_p": 0.9,
    "top_k": 40,
    "repetition_penalty": 1.1
}
```

## 開發指南

### 專案結構

```
maryweb/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI 主應用
│   ├── models.py        # 資料模型
│   ├── database.py      # 資料庫配置
│   ├── api.py          # API 路由
│   └── ai_engine.py    # AI 引擎
├── static/
│   ├── css/
│   │   └── style.css   # 樣式表
│   └── js/
│       └── app.js      # 前端邏輯
├── templates/
│   └── index.html      # 主頁面
├── models/              # AI 模型檔案
├── requirements.txt     # Python 依賴
└── README.md           # 專案說明
```

### 添加新功能

1. **新增 API 端點**：在 `app/api.py` 中添加路由
2. **更新資料模型**：在 `app/models.py` 中定義新的 Pydantic 模型
3. **擴展前端**：在 `templates/index.html` 中添加 UI 元素
4. **實現邏輯**：在 `static/js/app.js` 中添加 JavaScript 功能

### 測試

```bash
# 運行測試
pytest

# 檢查程式碼品質
flake8 app/
black app/
```

## 故障排除

### 常見問題

**Q: 模型載入失敗**
A: 檢查模型檔案路徑和記憶體是否足夠

**Q: API 請求失敗**
A: 確認後端服務正在運行，檢查防火牆設定

**Q: 前端無法載入**
A: 檢查靜態檔案路徑和瀏覽器控制台錯誤

**Q: 資料庫錯誤**
A: 確認 SQLite 檔案權限和路徑設定

### 日誌查看

```bash
# 查看應用日誌
tail -f logs/app.log

# 查看錯誤日誌
tail -f logs/error.log
```

## 效能優化

### 模型優化
- 使用量化模型減少記憶體使用
- 調整上下文長度平衡效能和品質
- 啟用 GPU 加速（如果可用）

### 資料庫優化
- 定期清理舊的聊天記錄
- 建立適當的資料庫索引
- 使用連線池管理資料庫連線

### 前端優化
- 啟用瀏覽器快取
- 實作虛擬滾動處理長對話
- 使用 WebSocket 實現即時通訊

## 貢獻指南

1. Fork 專案
2. 創建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 開啟 Pull Request

## 授權條款

本專案採用 MIT 授權條款 - 詳見 [LICENSE](LICENSE) 檔案

## 聯絡資訊

- 專案維護者：[Your Name]
- 電子郵件：[your.email@example.com]
- 專案連結：[https://github.com/username/maryweb]

## 更新日誌

### v1.0.0 (2024-01-XX)
- 初始版本發布
- 基本 TRPG 功能實現
- DeepSex 模型整合
- 網頁介面完成

---

**注意**：本專案僅供學習和研究使用，請遵守相關法律法規和道德準則。

特別感謝 :https://huggingface.co/collections/ValueFX9507/tifa-deepsexv2-mgrpo-67b0f0e99d15e90f2cfed096

