// DeepSex TRPG System - 前端 JavaScript 邏輯

class TRPGApp {
    constructor() {
        this.currentSession = null;
        this.currentCharacter = null;
        this.currentScene = null;
        this.messages = [];
        this.characters = [];
        this.scenes = [];
        this.summaries = [];
        this.isLoading = false;
        this.currentTheme = 'light'; // 新增主題狀態
        
        this.init();
    }

    init() {
        this.bindEvents();
        this.setupTooltips();
        this.loadSessions();
        this.loadTheme(); // 載入主題設定
    }

    bindEvents() {
        // 會話管理
        document.getElementById('btn-new-session')?.addEventListener('click', () => {
            this.showNewSessionModal();
        });

        document.getElementById('btn-create-session')?.addEventListener('click', () => {
            this.createNewSession();
        });

        // 角色管理
        document.getElementById('btn-add-character')?.addEventListener('click', () => {
            this.showAddCharacterModal();
        });

        document.getElementById('btn-create-character')?.addEventListener('click', () => {
            this.createCharacter();
        });

        // 場景管理
        document.getElementById('btn-save-scene')?.addEventListener('click', () => {
            this.saveScene();
        });

        // NPC和物品管理
        document.getElementById('btn-add-npc')?.addEventListener('click', () => {
            this.addSceneNpc();
        });

        document.getElementById('btn-add-item')?.addEventListener('click', () => {
            this.addSceneItem();
        });

        // 聊天功能
        document.getElementById('message-input')?.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        document.getElementById('btn-send-message')?.addEventListener('click', () => {
            this.sendMessage();
        });

        // 記憶摘要和匯出功能
        document.getElementById('btn-generate-summary')?.addEventListener('click', () => {
            this.generateMemorySummary();
        });

        document.getElementById('btn-export-session')?.addEventListener('click', () => {
            this.exportSession();
        });

        // 系統狀態
        document.getElementById('btn-system-status')?.addEventListener('click', () => {
            this.showSystemStatus();
        });

        // 主題切換
        document.getElementById('btn-theme-toggle')?.addEventListener('click', () => {
            this.toggleTheme();
        });

        // 模態框關閉事件
        document.querySelectorAll('[data-bs-dismiss="modal"]').forEach(btn => {
            btn.addEventListener('click', () => {
                this.clearModals();
            });
        });
    }

    setupTooltips() {
        // 初始化 Bootstrap 工具提示
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }

    // 會話管理
    async loadSessions() {
        try {
            const response = await fetch('/api/sessions');
            if (response.ok) {
                const sessions = await response.json();
                this.renderSessions(sessions);
            }
        } catch (error) {
            console.error('載入會話失敗:', error);
            this.showError('載入會話失敗');
        }
    }

    renderSessions(sessions) {
        const sessionList = document.getElementById('sessions-list');
        if (!sessionList) return;

        sessionList.innerHTML = '';
        
        if (sessions.length === 0) {
            sessionList.innerHTML = '<div class="text-muted text-center py-3">尚無會話</div>';
            return;
        }

        sessions.forEach(session => {
            const sessionItem = document.createElement('div');
            sessionItem.className = 'list-group-item';
            sessionItem.innerHTML = `
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <h6 class="mb-1">${session.name}</h6>
                        <small class="text-muted">${session.description || '無描述'}</small>
                    </div>
                    <small class="text-muted">${new Date(session.created_at).toLocaleDateString()}</small>
                </div>
            `;
            sessionItem.setAttribute('data-session-id', session.id); // 添加數據屬性
            
            sessionItem.addEventListener('click', () => {
                this.selectSession(session);
            });
            
            sessionList.appendChild(sessionItem);
        });
    }

    showNewSessionModal() {
        const modal = new bootstrap.Modal(document.getElementById('newSessionModal'));
        modal.show();
    }

    async createNewSession() {
        const name = document.getElementById('session-name-input').value.trim();
        const description = document.getElementById('session-description-input').value.trim();
        
        if (!name) {
            this.showError('請輸入會話名稱');
            return;
        }

        try {
            const response = await fetch('/api/sessions', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    name: name,
                    description: description
                })
            });

            if (response.ok) {
                const session = await response.json();
                this.currentSession = session;
                this.loadSessions();
                this.loadSessionData(session.id);
                
                // 關閉模態框
                bootstrap.Modal.getInstance(document.getElementById('newSessionModal')).hide();
                this.clearModals();
                
                this.showSuccess('會話創建成功');
            } else {
                const error = await response.json();
                this.showError(error.detail || '創建會話失敗');
            }
        } catch (error) {
            console.error('創建會話失敗:', error);
            this.showError('創建會話失敗');
        }
    }

    async selectSession(session) {
        this.currentSession = session;
        
        // 更新會話列表選中狀態
        document.querySelectorAll('#sessions-list .list-group-item').forEach(item => {
            item.classList.remove('active');
        });
        
        // 找到對應的會話項目並標記為選中
        const sessionItem = document.querySelector(`#sessions-list .list-group-item[data-session-id="${session.id}"]`);
        if (sessionItem) {
            sessionItem.classList.add('active');
        }
        
        // 顯示會話相關面板
        this.showSessionPanels();
        
        // 載入會話數據
        await this.loadSessionData(session.id);
    }

    // 顯示會話相關面板
    showSessionPanels() {
        const panels = [
            'session-info',
            'characters-panel', 
            'scene-panel',
            'chat-panel',
            'suggested-actions-panel',
            'summaries-panel'
        ];
        
        panels.forEach(panelId => {
            const panel = document.getElementById(panelId);
            if (panel) {
                panel.style.display = 'block';
            }
        });
    }

    async loadSessionData(sessionId) {
        console.log(`載入會話數據: ${sessionId}`);
        
        try {
            // 載入角色
            console.log('開始載入角色...');
            const charactersResponse = await fetch(`/api/sessions/${sessionId}/characters`);
            console.log(`角色 API 響應狀態: ${charactersResponse.status}`);
            
            if (charactersResponse.ok) {
                const characters = await charactersResponse.json();
                console.log(`載入到 ${characters.length} 個角色:`, characters);
                this.characters = characters;
                this.renderCharacters(characters);
                this.updateCharacterSelect(); // 更新角色選擇下拉選單
                this.updateSessionInfo(); // 更新會話資訊
            } else {
                console.error(`載入角色失敗: ${charactersResponse.status}`);
                const error = await charactersResponse.json();
                console.error('錯誤詳情:', error);
            }

            // 載入所有場景
            console.log('開始載入場景...');
            const scenesResponse = await fetch(`/api/sessions/${sessionId}/scenes`);
            console.log(`場景 API 響應狀態: ${scenesResponse.status}`);
            if (scenesResponse.ok) {
                const scenes = await scenesResponse.json();
                this.scenes = scenes;
                console.log(`載入到 ${scenes.length} 個場景:`, scenes);
                
                // 載入活動場景
                const activeSceneResponse = await fetch(`/api/sessions/${sessionId}/scenes/active`);
                if (activeSceneResponse.ok) {
                    this.currentScene = await activeSceneResponse.json();
                    console.log('活動場景載入成功:', this.currentScene);
                } else {
                    console.warn('載入活動場景失敗，使用第一個場景作為活動場景');
                    if (scenes.length > 0) {
                        this.currentScene = scenes[0];
                    }
                }
                
                this.renderScenes(scenes);
                this.updateSceneSelector(scenes);
            } else {
                console.warn(`載入場景失敗: ${scenesResponse.status}`);
                this.scenes = [];
                this.currentScene = null;
            }

            // 載入對話歷史
            console.log('開始載入對話歷史...');
            const messagesResponse = await fetch(`/api/sessions/${sessionId}/dialogue`);
            console.log(`對話歷史 API 響應狀態: ${messagesResponse.status}`);
            if (messagesResponse.ok) {
                const messages = await messagesResponse.json();
                this.messages = messages;
                this.renderMessages();
                console.log(`對話歷史載入成功，共 ${messages.length} 條訊息`);
            } else {
                console.warn(`載入對話歷史失敗: ${messagesResponse.status}`);
            }

            // 載入記憶摘要
            console.log('開始載入記憶摘要...');
            const summariesResponse = await fetch(`/api/sessions/${sessionId}/summaries`);
            console.log(`記憶摘要 API 響應狀態: ${summariesResponse.status}`);
            if (summariesResponse.ok) {
                const summaries = await summariesResponse.json();
                this.summaries = summaries;
                this.renderSummaries(summaries);
                console.log(`記憶摘要載入成功，共 ${summaries.length} 個摘要`);
            } else {
                console.warn(`載入記憶摘要失敗: ${summariesResponse.status}`);
            }
            
            console.log('會話數據載入完成');
        } catch (error) {
            console.error('載入會話數據失敗:', error);
        }
    }

    // 更新會話資訊
    updateSessionInfo() {
        if (!this.currentSession) return;
        
        console.log(`更新會話資訊: ${this.currentSession.name}, 角色數量: ${this.characters.length}`);
        
        // 更新角色數量
        const characterCountElement = document.getElementById('session-character-count');
        if (characterCountElement) {
            characterCountElement.textContent = this.characters.length;
            console.log(`更新角色數量顯示: ${this.characters.length}`);
        } else {
            console.warn('找不到 session-character-count 元素');
        }
        
        // 更新最後活動時間
        const lastActivityElement = document.getElementById('session-last-activity');
        if (lastActivityElement) {
            if (this.messages && this.messages.length > 0) {
                const lastMessage = this.messages[this.messages.length - 1];
                lastActivityElement.textContent = this.formatDate(lastMessage.timestamp);
                console.log(`更新最後活動時間: ${this.formatDate(lastMessage.timestamp)}`);
            } else {
                lastActivityElement.textContent = '無活動';
                console.log('設置最後活動時間為: 無活動');
            }
        } else {
            console.warn('找不到 session-last-activity 元素');
        }
    }

    // 角色管理
    showAddCharacterModal() {
        if (!this.currentSession) {
            this.showError('請先選擇一個會話');
            return;
        }
        
        const modal = new bootstrap.Modal(document.getElementById('addCharacterModal'));
        modal.show();
    }

    async createCharacter() {
        const name = document.getElementById('char-name').value.trim();
        const classType = document.getElementById('char-class').value;
        const level = parseInt(document.getElementById('char-level').value) || 1;
        const gender = document.getElementById('char-gender').value.trim();
        
        if (!name) {
            this.showError('請輸入角色名稱');
            return;
        }

        if (!classType) {
            this.showError('請選擇角色職業');
            return;
        }

        console.log(`創建角色: ${name}, 職業: ${classType}, 等級: ${level}, 性別: ${gender}`);

        try {
            const response = await fetch(`/api/sessions/${this.currentSession.id}/characters`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    name: name,
                    class_type: classType,
                    level: level,
                    gender: gender
                })
            });

            console.log(`創建角色 API 響應狀態: ${response.status}`);

            if (response.ok) {
                const newCharacter = await response.json();
                console.log('創建角色成功:', newCharacter);
                this.characters.push(newCharacter);
                this.renderCharacters(this.characters);
                this.updateCharacterSelect(); // 更新角色選擇下拉選單
                this.updateSessionInfo(); // 更新會話資訊

                // 關閉模態框
                bootstrap.Modal.getInstance(document.getElementById('addCharacterModal')).hide();
                this.clearModals();

                this.showSuccess('角色創建成功');
            } else {
                const error = await response.json();
                console.error('創建角色失敗:', error);
                this.showError(error.detail || '創建角色失敗');
            }
        } catch (error) {
            console.error('創建角色失敗:', error);
            this.showError('創建角色失敗');
        }
    }

    renderCharacters(characters) {
        console.log(`渲染角色列表，角色數量: ${characters.length}`, characters);
        
        const charactersList = document.getElementById('characters-list');
        if (!charactersList) {
            console.warn('找不到 characters-list 元素');
            return;
        }

        if (characters.length === 0) {
            charactersList.innerHTML = '<div class="text-muted text-center py-3">尚無角色</div>';
            console.log('角色列表為空，顯示預設訊息');
            return;
        }

        const charactersHtml = characters.map(char => `
            <div class="character-card" onclick="app.selectCharacter('${char.id}')">
                <div class="character-name">${char.name}</div>
                <div class="character-class">${char.class_type}</div>
                <div class="character-level">等級 ${char.level}</div>
                ${char.gender ? `<div class="character-gender">性別: ${char.gender}</div>` : ''}
            </div>
        `).join('');
        
        console.log('生成的角色 HTML:', charactersHtml);
        charactersList.innerHTML = charactersHtml;
        console.log('角色列表渲染完成');
    }

    selectCharacter(characterId) {
        // 實現角色選擇邏輯
        console.log('選擇角色:', characterId);
    }

    updateCharacterSelect() {
        const characterSelect = document.getElementById('character-select');
        if (!characterSelect) {
            console.warn('找不到 character-select 元素');
            return;
        }

        console.log(`更新角色選擇下拉選單，當前角色數量: ${this.characters.length}`);

        // 清空現有選項
        characterSelect.innerHTML = '<option value="">選擇角色</option>';
        
        // 添加角色選項
        this.characters.forEach((char, index) => {
            console.log(`添加角色選項 ${index + 1}: ${char.name} (ID: ${char.id})`);
            const option = document.createElement('option');
            option.value = char.id;
            option.textContent = char.name;
            characterSelect.appendChild(option);
        });

        console.log(`角色選擇下拉選單更新完成，總選項數: ${characterSelect.options.length}`);
    }

    // 場景管理
    showEditSceneModal() {
        if (!this.currentSession) {
            this.showError('請先選擇一個會話');
            return;
        }
        
        // 如果已有場景且不是臨時場景，載入現有數據到編輯表單
        if (this.currentScene && this.currentScene.id) {
            this.loadSceneToEditForm(this.currentScene);
        } else {
            // 清空表單並初始化新場景
            this.clearSceneEditForm();
        }
        
        const modal = new bootstrap.Modal(document.getElementById('editSceneModal'));
        modal.show();
    }

    // 載入場景數據到編輯表單
    loadSceneToEditForm(scene) {
        document.getElementById('scene-name').value = scene.name || '';
        document.getElementById('scene-description').value = scene.description || '';
        document.getElementById('scene-location').value = scene.location || '';
        document.getElementById('scene-time').value = scene.time_period || '';
        document.getElementById('scene-atmosphere').value = scene.atmosphere || '';
        
        // 載入NPC和物品列表
        this.renderSceneNpcs(scene.npcs || []);
        this.renderSceneItems(scene.items || []);
        
        // 更新模態框標題
        document.querySelector('#editSceneModal .modal-title').textContent = '編輯場景';
        document.getElementById('btn-save-scene').textContent = '更新場景';
    }

    // 清空場景編輯表單
    clearSceneEditForm() {
        document.getElementById('scene-name').value = '';
        document.getElementById('scene-description').value = '';
        document.getElementById('scene-location').value = '';
        document.getElementById('scene-time').value = '';
        document.getElementById('scene-atmosphere').value = '';
        
        // 清空NPC和物品列表
        this.renderSceneNpcs([]);
        this.renderSceneItems([]);
        
        // 重置當前場景為新場景狀態（沒有ID表示是新場景）
        this.currentScene = { npcs: [], items: [] };
        
        // 更新模態框標題
        document.querySelector('#editSceneModal .modal-title').textContent = '創建場景';
        document.getElementById('btn-save-scene').textContent = '創建場景';
    }

    // 渲染場景NPC列表
    renderSceneNpcs(npcs) {
        const npcsList = document.getElementById('scene-npcs-list');
        if (!npcsList) return;

        if (npcs.length === 0) {
            npcsList.innerHTML = '<div class="text-muted small">尚無NPC</div>';
            return;
        }

        npcsList.innerHTML = npcs.map((npc, index) => `
            <div class="d-flex align-items-center mb-1">
                <span class="badge bg-primary me-2">${npc}</span>
                <button type="button" class="btn btn-sm btn-outline-danger" onclick="app.removeSceneNpc(${index})">
                    <i class="fas fa-times"></i>
                </button>
            </div>
        `).join('');
    }

    // 渲染場景物品列表
    renderSceneItems(items) {
        const itemsList = document.getElementById('scene-items-list');
        if (!itemsList) return;

        if (items.length === 0) {
            itemsList.innerHTML = '<div class="text-muted small">尚無物品</div>';
            return;
        }

        itemsList.innerHTML = items.map((item, index) => `
            <div class="d-flex align-items-center mb-1">
                <span class="badge bg-success me-2">${item}</span>
                <button type="button" class="btn btn-sm btn-outline-danger" onclick="app.removeSceneItem(${index})">
                    <i class="fas fa-times"></i>
                </button>
            </div>
        `).join('');
    }

    // 添加場景NPC
    addSceneNpc() {
        const input = document.getElementById('scene-npc-input');
        const npcName = input.value.trim();
        
        if (!npcName) {
            this.showError('請輸入NPC名稱');
            return;
        }

        if (!this.currentScene.npcs) {
            this.currentScene.npcs = [];
        }

        if (this.currentScene.npcs.includes(npcName)) {
            this.showError('此NPC已存在');
            return;
        }

        this.currentScene.npcs.push(npcName);
        this.renderSceneNpcs(this.currentScene.npcs);
        input.value = '';
    }

    // 移除場景NPC
    removeSceneNpc(index) {
        if (!this.currentScene || !this.currentScene.npcs) return;
        
        this.currentScene.npcs.splice(index, 1);
        this.renderSceneNpcs(this.currentScene.npcs);
    }

    // 添加場景物品
    addSceneItem() {
        const input = document.getElementById('scene-item-input');
        const itemName = input.value.trim();
        
        if (!itemName) {
            this.showError('請輸入物品名稱');
            return;
        }

        if (!this.currentScene.items) {
            this.currentScene.items = [];
        }

        if (this.currentScene.items.includes(itemName)) {
            this.showError('此物品已存在');
            return;
        }

        this.currentScene.items.push(itemName);
        this.renderSceneItems(this.currentScene.items);
        input.value = '';
    }

    // 移除場景物品
    removeSceneItem(index) {
        if (!this.currentScene || !this.currentScene.items) return;
        
        this.currentScene.items.splice(index, 1);
        this.renderSceneItems(this.currentScene.items);
    }

    async saveScene() {
        const name = document.getElementById('scene-name').value.trim();
        const description = document.getElementById('scene-description').value.trim();
        const location = document.getElementById('scene-location').value.trim();
        const timePeriod = document.getElementById('scene-time').value.trim();
        const atmosphere = document.getElementById('scene-atmosphere').value.trim();
        
        if (!name || !description) {
            this.showError('請填寫場景名稱和描述');
            return;
        }

        if (!this.currentSession) {
            this.showError('請先選擇一個會話');
            return;
        }

        // 設置加載狀態
        const saveBtn = document.getElementById('btn-save-scene');
        const originalText = saveBtn.innerHTML;
        saveBtn.disabled = true;
        saveBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>儲存中...';

        try {
            const scene = {
                name: name,
                description: description,
                location: location,
                time_period: timePeriod,
                atmosphere: atmosphere,
                npcs: this.currentScene ? (this.currentScene.npcs || []) : [],
                items: this.currentScene ? (this.currentScene.items || []) : []
            };

            // 如果是編輯現有場景，保留ID
            if (this.currentScene && this.currentScene.id) {
                scene.id = this.currentScene.id;
            }

            const response = await fetch(`/api/sessions/${this.currentSession.id}/scenes`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(scene)
            });

            if (response.ok) {
                const savedScene = await response.json();
                
                // 更新場景列表
                if (this.currentScene && this.currentScene.id) {
                    // 更新現有場景
                    const index = this.scenes.findIndex(s => s.id === this.currentScene.id);
                    if (index !== -1) {
                        this.scenes[index] = savedScene;
                    }
                } else {
                    // 添加新場景
                    this.scenes.push(savedScene);
                }
                
                // 如果是第一個場景，設為活動場景
                if (this.scenes.length === 1) {
                    this.currentScene = savedScene;
                }
                
                // 重新渲染場景列表和選擇器
                this.renderScenes(this.scenes);
                this.updateSceneSelector(this.scenes);
                
                const message = this.currentScene && this.currentScene.id ? '場景更新成功' : '場景創建成功';
                this.showSuccess(message);
                
                // 詢問用戶是否要關閉模態框
                if (this.scenes.length > 1) {
                    const shouldClose = confirm(`${message}！是否要關閉編輯視窗？`);
                    if (shouldClose) {
                        bootstrap.Modal.getInstance(document.getElementById('editSceneModal')).hide();
                        // 清空表單，準備創建下一個場景
                        this.clearSceneEditForm();
                    }
                } else {
                    // 如果是第一個場景，自動關閉並清空表單
                    bootstrap.Modal.getInstance(document.getElementById('editSceneModal')).hide();
                    this.clearSceneEditForm();
                }
            } else {
                const error = await response.json();
                this.showError(error.detail || '設定場景失敗');
            }
        } catch (error) {
            console.error('設定場景失敗:', error);
            this.showError('設定場景失敗：網路錯誤');
        } finally {
            // 恢復按鈕狀態
            saveBtn.disabled = false;
            saveBtn.innerHTML = originalText;
        }
    }

    // 刪除場景
    async deleteScene(sceneId) {
        if (!this.currentSession || !sceneId) {
            this.showError('沒有可刪除的場景');
            return;
        }

        // 找到要刪除的場景
        const sceneToDelete = this.scenes.find(scene => scene.id === sceneId);
        if (!sceneToDelete) {
            this.showError('找不到指定的場景');
            return;
        }

        // 更詳細的確認提示
        const isActiveScene = sceneToDelete.id === this.currentScene?.id;
        const confirmMessage = isActiveScene 
            ? `確定要刪除活動場景「${sceneToDelete.name}」嗎？\n\n此場景目前是活動場景，刪除後將自動切換到第一個可用場景。\n\n此操作無法撤銷。`
            : `確定要刪除場景「${sceneToDelete.name}」嗎？\n\n此操作無法撤銷。`;
        
        if (!confirm(confirmMessage)) {
            return;
        }

        try {
            // 設置加載狀態
            const deleteBtn = document.querySelector(`button[onclick="app.deleteScene('${sceneId}')"]`);
            if (deleteBtn) {
                const originalText = deleteBtn.innerHTML;
                deleteBtn.disabled = true;
                deleteBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
            }

            const response = await fetch(`/api/sessions/${this.currentSession.id}/scenes/${sceneId}`, {
                method: 'DELETE'
            });

            if (response.ok) {
                // 刪除成功後，重新載入場景列表並切換到第一個場景
                this.scenes = this.scenes.filter(scene => scene.id !== sceneId);
                
                if (this.scenes.length > 0) {
                    if (isActiveScene) {
                        // 如果刪除的是活動場景，自動切換到第一個場景
                        this.currentScene = this.scenes[0];
                        this.showSuccess(`場景「${sceneToDelete.name}」刪除成功，已自動切換到場景「${this.currentScene.name}」`);
                    } else {
                        this.currentScene = this.scenes.find(s => s.id === this.currentScene?.id) || this.scenes[0];
                        this.showSuccess(`場景「${sceneToDelete.name}」刪除成功`);
                    }
                } else {
                    this.currentScene = null;
                    this.showSuccess(`場景「${sceneToDelete.name}」刪除成功，會話中已無場景`);
                }
                
                this.renderScenes(this.scenes);
                this.updateSceneSelector(this.scenes);
            } else {
                const error = await response.json();
                this.showError(error.detail || '刪除場景失敗');
            }
        } catch (error) {
            console.error('刪除場景失敗:', error);
            this.showError('刪除場景失敗：網路錯誤');
        } finally {
            // 恢復按鈕狀態
            if (deleteBtn) {
                deleteBtn.disabled = false;
                deleteBtn.innerHTML = '<i class="fas fa-trash"></i>';
            }
        }
    }

    renderScenes(scenes) {
        const scenesList = document.getElementById('scenes-list');
        const currentSceneDisplay = document.getElementById('current-scene-display');
        
        if (!scenesList || !currentSceneDisplay) return;

        // 渲染場景列表
        if (scenes.length === 0) {
            scenesList.innerHTML = `
                <div class="text-muted text-center py-4">
                    <i class="fas fa-map fa-3x mb-3 text-muted"></i>
                    <div class="h6 mb-2">尚無場景設定</div>
                    <div class="small">點擊「新增場景」按鈕創建第一個場景</div>
                </div>
            `;
            currentSceneDisplay.innerHTML = '';
            return;
        }

        // 計算場景統計信息
        const totalNpcs = scenes.reduce((sum, scene) => sum + (scene.npcs?.length || 0), 0);
        const totalItems = scenes.reduce((sum, scene) => sum + (scene.items?.length || 0), 0);

        // 渲染場景列表
        scenesList.innerHTML = `
            <div class="mb-3">
                <div class="d-flex justify-content-between align-items-center mb-2">
                    <h6 class="text-primary mb-0">
                        <i class="fas fa-list me-1"></i>場景列表 (${scenes.length})
                    </h6>
                    <div class="small text-muted">
                        <span class="me-3"><i class="fas fa-users me-1"></i>NPC: ${totalNpcs}</span>
                        <span><i class="fas fa-box me-1"></i>物品: ${totalItems}</span>
                    </div>
                </div>
                <div class="list-group">
                    ${scenes.map(scene => {
                        const isActive = scene.id === this.currentScene?.id;
                        const npcCount = scene.npcs?.length || 0;
                        const itemCount = scene.items?.length || 0;
                        
                        return `
                            <div class="list-group-item ${isActive ? 'active' : ''} ${isActive ? 'border-primary' : ''}">
                                <div class="d-flex justify-content-between align-items-start">
                                    <div class="flex-grow-1">
                                        <div class="d-flex align-items-center mb-1">
                                            <h6 class="mb-0 ${isActive ? 'text-white' : ''}">${scene.name}</h6>
                                            ${isActive ? '<span class="badge bg-warning text-dark ms-2">活動中</span>' : ''}
                                        </div>
                                        <div class="small ${isActive ? 'text-white-50' : 'text-muted'} mb-2">
                                            ${scene.description}
                                        </div>
                                        <div class="d-flex gap-3 small ${isActive ? 'text-white-50' : 'text-muted'}">
                                            ${scene.location ? `<span><i class="fas fa-map-marker-alt me-1"></i>${scene.location}</span>` : ''}
                                            ${scene.time_period ? `<span><i class="fas fa-clock me-1"></i>${scene.time_period}</span>` : ''}
                                            <span><i class="fas fa-users me-1"></i>${npcCount} NPC</span>
                                            <span><i class="fas fa-box me-1"></i>${itemCount} 物品</span>
                                        </div>
                                    </div>
                                    <div class="btn-group btn-group-sm ms-2">
                                        <button class="btn btn-outline-info btn-sm" onclick="app.previewScene('${scene.id}')" 
                                                title="預覽場景">
                                            <i class="fas fa-eye"></i>
                                        </button>
                                        <button class="btn btn-outline-primary btn-sm" onclick="app.editScene('${scene.id}')" 
                                                title="編輯場景">
                                            <i class="fas fa-edit"></i>
                                        </button>
                                        <button class="btn btn-outline-secondary btn-sm" onclick="app.duplicateScene('${scene.id}')" 
                                                title="複製場景">
                                            <i class="fas fa-copy"></i>
                                        </button>
                                        <button class="btn btn-outline-danger btn-sm" onclick="app.deleteScene('${scene.id}')" 
                                                title="刪除場景">
                                            <i class="fas fa-trash"></i>
                                        </button>
                                    </div>
                                </div>
                            </div>
                        `;
                    }).join('')}
                </div>
            </div>
        `;

        // 渲染當前活動場景
        if (this.currentScene) {
            currentSceneDisplay.innerHTML = `
                <div class="card border-primary">
                    <div class="card-header bg-primary text-white">
                        <h6 class="mb-0">
                            <i class="fas fa-star me-1"></i>當前活動場景
                        </h6>
                    </div>
                    <div class="card-body">
                        <div class="scene-info">
                            <div class="scene-header mb-3">
                                <h5 class="scene-name mb-2 text-primary">${this.currentScene.name}</h5>
                                <div class="scene-description text-muted">${this.currentScene.description}</div>
                            </div>
                            <div class="scene-details">
                                ${this.currentScene.location ? `
                                    <div class="scene-detail-item mb-2">
                                        <i class="fas fa-map-marker-alt text-primary me-2"></i>
                                        <strong>地理位置:</strong> ${this.currentScene.location}
                                    </div>
                                ` : ''}
                                ${this.currentScene.time_period ? `
                                    <div class="scene-detail-item mb-2">
                                        <i class="fas fa-clock text-warning me-2"></i>
                                        <strong>時間背景:</strong> ${this.currentScene.time_period}
                                    </div>
                                ` : ''}
                                ${this.currentScene.atmosphere ? `
                                    <div class="scene-detail-item mb-2">
                                        <i class="fas fa-moon text-info me-2"></i>
                                        <strong>氛圍描述:</strong> ${this.currentScene.atmosphere}
                                    </div>
                                ` : ''}
                            </div>
                            
                            <!-- NPC列表 -->
                            ${this.currentScene.npcs && this.currentScene.npcs.length > 0 ? `
                                <div class="scene-npcs mt-3">
                                    <h6 class="text-primary mb-2">
                                        <i class="fas fa-users me-1"></i>場景NPC (${this.currentScene.npcs.length})
                                    </h6>
                                    <div class="d-flex flex-wrap gap-1">
                                        ${this.currentScene.npcs.map(npc => `
                                            <span class="badge bg-primary">${npc}</span>
                                        `).join('')}
                                    </div>
                                </div>
                            ` : ''}
                            
                            <!-- 物品列表 -->
                            ${this.currentScene.items && this.currentScene.items.length > 0 ? `
                                <div class="scene-items mt-3">
                                    <h6 class="text-success mb-2">
                                        <i class="fas fa-box me-1"></i>場景物品 (${this.currentScene.items.length})
                                    </h6>
                                    <div class="d-flex flex-wrap gap-1">
                                        ${this.currentScene.items.map(item => `
                                            <span class="badge bg-success">${item}</span>
                                        `).join('')}
                                    </div>
                                </div>
                            ` : ''}
                        </div>
                    </div>
                </div>
            `;
        } else {
            currentSceneDisplay.innerHTML = `
                <div class="text-muted text-center py-4">
                    <i class="fas fa-exclamation-triangle fa-3x mb-3 text-warning"></i>
                    <div class="h6 mb-2">沒有活動場景</div>
                    <div class="small">請選擇一個場景作為活動場景</div>
                </div>
            `;
        }
    }

    updateSceneSelector(scenes) {
        const sceneSelector = document.getElementById('scene-selector');
        if (!sceneSelector) return;

        // 清空現有選項
        sceneSelector.innerHTML = '<option value="">選擇場景...</option>';
        
        // 添加場景選項
        scenes.forEach(scene => {
            const option = document.createElement('option');
            option.value = scene.id;
            option.textContent = scene.name;
            if (scene.id === this.currentScene?.id) {
                option.selected = true;
            }
            sceneSelector.appendChild(option);
        });
    }

    async selectScene(sceneId) {
        if (!sceneId || !this.currentSession) return;

        // 找到要切換的場景
        const targetScene = this.scenes.find(scene => scene.id === sceneId);
        if (!targetScene) {
            this.showError('找不到指定的場景');
            return;
        }

        // 如果已經是當前場景，不需要切換
        if (this.currentScene && this.currentScene.id === sceneId) {
            this.showNotification('此場景已經是活動場景', 'info');
            return;
        }

        try {
            // 設置加載狀態
            const sceneSelector = document.getElementById('scene-selector');
            if (sceneSelector) {
                sceneSelector.disabled = true;
            }

            const response = await fetch(`/api/sessions/${this.currentSession.id}/scenes/${sceneId}/activate`, {
                method: 'PUT'
            });

            if (response.ok) {
                // 更新當前場景
                this.currentScene = targetScene;
                this.renderScenes(this.scenes);
                this.updateSceneSelector(this.scenes);
                this.showSuccess(`已切換到場景「${targetScene.name}」`);
            } else {
                const error = await response.json();
                this.showError(error.detail || '場景切換失敗');
                // 恢復選擇器狀態
                this.updateSceneSelector(this.scenes);
            }
        } catch (error) {
            console.error('場景切換失敗:', error);
            this.showError('場景切換失敗：網路錯誤');
            // 恢復選擇器狀態
            this.updateSceneSelector(this.scenes);
        } finally {
            // 恢復選擇器狀態
            if (sceneSelector) {
                sceneSelector.disabled = false;
            }
        }
    }

    editScene(sceneId) {
        const scene = this.scenes.find(s => s.id === sceneId);
        if (scene) {
            this.currentScene = scene;
            this.showEditSceneModal();
        } else {
            this.showError('找不到指定的場景');
        }
    }

    // 預覽場景
    previewScene(sceneId) {
        const scene = this.scenes.find(s => s.id === sceneId);
        if (!scene) {
            this.showError('找不到指定的場景');
            return;
        }

        // 創建預覽模態框
        const previewModal = document.createElement('div');
        previewModal.className = 'modal fade';
        previewModal.id = 'scenePreviewModal';
        previewModal.innerHTML = `
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">
                            <i class="fas fa-eye me-2"></i>場景預覽：${scene.name}
                        </h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="scene-preview">
                            <div class="scene-header mb-4">
                                <h4 class="text-primary mb-2">${scene.name}</h4>
                                <p class="text-muted lead">${scene.description}</p>
                            </div>
                            
                            <div class="scene-details mb-4">
                                ${scene.location ? `
                                    <div class="scene-detail-item mb-3">
                                        <h6 class="text-primary mb-2">
                                            <i class="fas fa-map-marker-alt me-2"></i>地理位置
                                        </h6>
                                        <p class="mb-0">${scene.location}</p>
                                    </div>
                                ` : ''}
                                
                                ${scene.time_period ? `
                                    <div class="scene-detail-item mb-3">
                                        <h6 class="text-warning mb-2">
                                            <i class="fas fa-clock me-2"></i>時間背景
                                        </h6>
                                        <p class="mb-0">${scene.time_period}</p>
                                    </div>
                                ` : ''}
                                
                                ${scene.atmosphere ? `
                                    <div class="scene-detail-item mb-3">
                                        <h6 class="text-info mb-2">
                                            <i class="fas fa-moon me-2"></i>氛圍描述
                                        </h6>
                                        <p class="mb-0">${scene.atmosphere}</p>
                                    </div>
                                ` : ''}
                            </div>
                            
                            ${scene.npcs && scene.npcs.length > 0 ? `
                                <div class="scene-npcs mb-4">
                                    <h6 class="text-primary mb-3">
                                        <i class="fas fa-users me-2"></i>場景NPC (${scene.npcs.length})
                                    </h6>
                                    <div class="d-flex flex-wrap gap-2">
                                        ${scene.npcs.map(npc => `
                                            <span class="badge bg-primary fs-6 px-3 py-2">${npc}</span>
                                        `).join('')}
                                    </div>
                                </div>
                            ` : ''}
                            
                            ${scene.items && scene.items.length > 0 ? `
                                <div class="scene-items mb-4">
                                    <h6 class="text-success mb-3">
                                        <i class="fas fa-box me-2"></i>場景物品 (${scene.items.length})
                                    </h6>
                                    <div class="d-flex flex-wrap gap-2">
                                        ${scene.items.map(item => `
                                            <span class="badge bg-success fs-6 px-3 py-2">${item}</span>
                                        `).join('')}
                                    </div>
                                </div>
                            ` : ''}
                            
                            <div class="scene-meta text-muted small">
                                <div class="row">
                                    <div class="col-6">
                                        <strong>創建時間:</strong> ${this.formatDate(scene.created_at)}
                                    </div>
                                    <div class="col-6">
                                        <strong>更新時間:</strong> ${this.formatDate(scene.updated_at)}
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">關閉</button>
                        <button type="button" class="btn btn-primary" onclick="app.editScene('${scene.id}')" data-bs-dismiss="modal">
                            <i class="fas fa-edit me-1"></i>編輯場景
                        </button>
                    </div>
                </div>
            </div>
        `;

        // 添加到頁面並顯示
        document.body.appendChild(previewModal);
        const modal = new bootstrap.Modal(previewModal);
        modal.show();

        // 模態框關閉後清理
        previewModal.addEventListener('hidden.bs.modal', () => {
            document.body.removeChild(previewModal);
        });
    }

    // 複製場景
    async duplicateScene(sceneId) {
        const originalScene = this.scenes.find(s => s.id === sceneId);
        if (!originalScene) {
            this.showError('找不到指定的場景');
            return;
        }

        if (!confirm(`確定要複製場景「${originalScene.name}」嗎？\n\n複製後的場景將包含相同的NPC和物品，您可以稍後進行修改。`)) {
            return;
        }

        try {
            // 創建複製場景
            const duplicatedScene = {
                name: `${originalScene.name} (複製)`,
                description: originalScene.description,
                location: originalScene.location,
                time_period: originalScene.time_period,
                atmosphere: originalScene.atmosphere,
                npcs: [...(originalScene.npcs || [])],
                items: [...(originalScene.items || [])]
            };

            const response = await fetch(`/api/sessions/${this.currentSession.id}/scenes`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(duplicatedScene)
            });

            if (response.ok) {
                const savedScene = await response.json();
                this.scenes.push(savedScene);
                this.renderScenes(this.scenes);
                this.updateSceneSelector(this.scenes);
                this.showSuccess(`場景「${originalScene.name}」複製成功`);
                
                // 自動編輯複製的場景
                setTimeout(() => {
                    this.editScene(savedScene.id);
                }, 500);
            } else {
                const error = await response.json();
                this.showError(error.detail || '複製場景失敗');
            }
        } catch (error) {
            console.error('複製場景失敗:', error);
            this.showError('複製場景失敗：網路錯誤');
        }
    }

    // 記憶摘要
    renderSummaries(summaries) {
        const summaryPanel = document.getElementById('summaries-panel');
        if (!summaryPanel) return;

        if (summaries.length === 0) {
            summaryPanel.innerHTML = '<div class="text-muted text-center py-3">尚無摘要</div>';
            return;
        }

        summaryPanel.innerHTML = summaries.map(summary => `
            <div class="summary-card mb-3 p-3 border rounded">
                <div class="summary-header fw-bold mb-2">記憶摘要 #${summary.id}</div>
                <div class="summary-content mb-2">${summary.content}</div>
                <div class="summary-meta text-muted small">
                    創建時間: ${this.formatDate(summary.created_at)}
                </div>
            </div>
        `).join('');
    }

    // 聊天功能
    async sendMessage() {
        if (!this.currentSession) {
            this.showError('請先選擇一個會話');
            return;
        }

        const messageInput = document.getElementById('message-input');
        const characterSelect = document.getElementById('character-select');
        const message = messageInput.value.trim();
        const characterId = characterSelect.value;

        if (!message) {
            this.showError('請輸入訊息');
            return;
        }

        if (!characterId) {
            this.showError('請選擇一個角色');
            return;
        }

        try {
            this.setLoading(true);

            // 添加用戶訊息到對話
            const userMessage = {
                id: Date.now().toString(),
                character_id: characterId,
                character_name: characterSelect.options[characterSelect.selectedIndex].text,
                content: message,
                message_type: 'user',
                timestamp: new Date().toISOString()
            };

            this.messages.push(userMessage);
            this.renderMessages();

            // 清空輸入框
            messageInput.value = '';

            // 發送請求到後端
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    character_id: characterId,
                    session_id: this.currentSession.id,
                    context: {
                        current_scene: this.currentScene,
                        character: this.currentCharacter
                    }
                })
            });

            if (response.ok) {
                const aiResponse = await response.json();
                
                // 添加AI回應到對話
                const aiMessage = {
                    id: Date.now().toString(),
                    character_id: null,
                    character_name: aiResponse.character_name || 'AI',
                    content: aiResponse.message,
                    message_type: 'ai',
                    timestamp: new Date().toISOString(),
                    suggested_actions: aiResponse.suggested_actions || []
                };

                this.messages.push(aiMessage);
                this.renderMessages();

                // 檢查是否需要生成記憶摘要
                if (this.messages.length % 10 === 0) {
                    this.generateMemorySummary();
                }

                // 顯示建議動作
                if (aiResponse.suggested_actions && aiResponse.suggested_actions.length > 0) {
                    this.showSuggestedActions(aiResponse.suggested_actions);
                }
            } else {
                throw new Error('AI回應失敗');
            }
        } catch (error) {
            console.error('發送訊息失敗:', error);
            this.showError('發送訊息失敗: ' + error.message);
        } finally {
            this.setLoading(false);
        }
    }

    renderMessages() {
        const chatMessages = document.getElementById('chat-messages');
        if (!chatMessages) return;

        chatMessages.innerHTML = this.messages.map(msg => `
            <div class="chat-message ${msg.message_type} fade-in">
                <div class="message-header">
                    ${msg.message_type === 'user' ? msg.character_name || '你' : 'AI'}
                </div>
                <div class="message-content">${msg.content}</div>
                ${msg.suggested_actions && msg.suggested_actions.length > 0 ? `
                    <div class="suggested-actions">
                        <small class="text-muted">建議動作:</small>
                        <div class="action-buttons">
                            ${msg.suggested_actions.map(action => `
                                <button class="btn btn-sm btn-outline-primary me-1 mb-1" 
                                        onclick="app.executeSuggestedAction('${action}')">
                                    ${action}
                                </button>
                            `).join('')}
                        </div>
                    </div>
                ` : ''}
                <div class="message-time">
                    ${new Date(msg.timestamp).toLocaleTimeString()}
                </div>
            </div>
        `).join('');

        // 滾動到底部
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    // 生成記憶摘要
    async generateMemorySummary() {
        if (!this.currentSession || this.messages.length === 0) return;

        try {
            this.setLoading(true);
            
            const response = await fetch('/api/sessions/' + this.currentSession.id + '/summaries', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    session_id: this.currentSession.id,
                    messages: this.messages.slice(-10), // 最近10條消息
                    context: {
                        current_scene: this.currentScene,
                        current_character: this.currentCharacter
                    }
                })
            });

            if (response.ok) {
                const result = await response.json();
                this.showSuccess('記憶摘要已生成');
                
                // 重新載入會話數據以更新摘要列表
                await this.loadSessionData(this.currentSession.id);
            } else {
                throw new Error('生成摘要失敗');
            }
        } catch (error) {
            console.error('生成記憶摘要失敗:', error);
            this.showError('生成記憶摘要失敗: ' + error.message);
        } finally {
            this.setLoading(false);
        }
    }

    // 顯示建議動作
    showSuggestedActions(actions) {
        if (!actions || actions.length === 0) return;

        const actionsContainer = document.getElementById('suggested-actions');
        if (!actionsContainer) return;

        actionsContainer.innerHTML = `
            <div class="card">
                <div class="card-header">
                    <h6 class="mb-0">
                        <i class="fas fa-lightbulb me-2"></i>AI 建議動作
                    </h6>
                </div>
                <div class="card-body">
                    <div class="d-flex flex-wrap gap-2">
                        ${actions.map(action => `
                            <button class="btn btn-outline-primary btn-sm" 
                                    onclick="app.executeSuggestedAction('${action}')">
                                ${action}
                            </button>
                        `).join('')}
                    </div>
                </div>
            </div>
        `;
    }

    // 執行建議動作
    executeSuggestedAction(action) {
        if (!this.currentSession) {
            this.showError('請先選擇一個會話');
            return;
        }

        // 將建議動作作為用戶消息發送
        const messageInput = document.getElementById('message-input');
        if (messageInput) {
            messageInput.value = action;
            this.sendMessage();
        }
    }

    // 匯出會話
    exportSession() {
        if (!this.currentSession) {
            this.showError('請先選擇一個會話');
            return;
        }

        try {
            const sessionData = {
                session: this.currentSession,
                characters: this.characters || [],
                scenes: this.scenes || [],
                messages: this.messages || [],
                summaries: this.summaries || []
            };

            const dataStr = JSON.stringify(sessionData, null, 2);
            const dataBlob = new Blob([dataStr], { type: 'application/json' });
            
            const link = document.createElement('a');
            link.href = URL.createObjectURL(dataBlob);
            link.download = `session_${this.currentSession.name}_${new Date().toISOString().split('T')[0]}.json`;
            link.click();
            
            URL.revokeObjectURL(link.href);
            this.showSuccess('會話匯出成功');
        } catch (error) {
            console.error('匯出會話失敗:', error);
            this.showError('匯出會話失敗');
        }
    }

    setLoading(loading) {
        this.isLoading = loading;
        const sendBtn = document.getElementById('btn-send-message');
        const input = document.getElementById('message-input');
        
        if (loading) {
            sendBtn.disabled = true;
            input.disabled = true;
            sendBtn.innerHTML = '<span class="loading"></span>';
        } else {
            sendBtn.disabled = false;
            input.disabled = false;
            sendBtn.innerHTML = '<i class="fas fa-paper-plane me-1"></i>發送';
        }
    }

    // 工具函數
    clearModals() {
        // 清空所有模態框的表單
        document.querySelectorAll('form').forEach(form => {
            form.reset();
        });
    }

    showError(message) {
        this.showNotification(message, 'error');
    }

    showSuccess(message) {
        this.showNotification(message, 'success');
    }

    showNotification(message, type = 'info') {
        // 創建通知元素
        const notification = document.createElement('div');
        notification.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show position-fixed`;
        notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
        notification.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

        document.body.appendChild(notification);

        // 自動移除
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, 5000);
    }

    // 實用工具方法
    formatDate(dateString) {
        return new Date(dateString).toLocaleString('zh-TW');
    }

    truncateText(text, maxLength = 100) {
        if (text.length <= maxLength) return text;
        return text.substring(0, maxLength) + '...';
    }

    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    // 主題管理
    loadTheme() {
        const savedTheme = localStorage.getItem('theme') || 'light';
        this.setTheme(savedTheme);
    }

    setTheme(theme) {
        this.currentTheme = theme;
        document.body.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);
        
        // 更新主題切換按鈕文字
        const themeBtn = document.getElementById('btn-theme-toggle');
        if (themeBtn) {
            themeBtn.innerHTML = theme === 'light' ? 
                '<i class="fas fa-moon me-1"></i>深色主題' : 
                '<i class="fas fa-sun me-1"></i>淺色主題';
        }
    }

    toggleTheme() {
        const newTheme = this.currentTheme === 'light' ? 'dark' : 'light';
        this.setTheme(newTheme);
    }

    // 系統狀態
    async showSystemStatus() {
        try {
            const response = await fetch('/api/status');
            if (response.ok) {
                const status = await response.json();
                this.showSystemStatusModal(status);
            } else {
                this.showError('獲取系統狀態失敗');
            }
        } catch (error) {
            console.error('獲取系統狀態失敗:', error);
            this.showError('獲取系統狀態失敗');
        }
    }

    showSystemStatusModal(status) {
        // 創建系統狀態模態框
        const modalHtml = `
            <div class="modal fade" id="systemStatusModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">
                                <i class="fas fa-cog me-2"></i>系統狀態
                            </h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <div class="row">
                                <div class="col-md-6">
                                    <h6>系統資訊</h6>
                                    <p><strong>名稱:</strong> ${status.system}</p>
                                    <p><strong>版本:</strong> ${status.version}</p>
                                    <p><strong>狀態:</strong> <span class="badge bg-success">${status.status}</span></p>
                                </div>
                                <div class="col-md-6">
                                    <h6>AI模型</h6>
                                    <p><strong>狀態:</strong> <span class="badge bg-success">${status.ai_model.status}</span></p>
                                    <p><strong>模型:</strong> ${status.ai_model.model_name}</p>
                                    <p><strong>載入時間:</strong> ${status.ai_model.load_time}</p>
                                </div>
                            </div>
                            <hr>
                            <div class="row">
                                <div class="col-md-12">
                                    <h6>統計資訊</h6>
                                    <div class="row">
                                        <div class="col-md-4">
                                            <div class="text-center">
                                                <h4 class="text-primary">${status.statistics.total_sessions}</h4>
                                                <small>總會話數</small>
                                            </div>
                                        </div>
                                        <div class="col-md-4">
                                            <div class="text-center">
                                                <h4 class="text-success">${status.statistics.active_sessions}</h4>
                                                <small>活躍會話</small>
                                            </div>
                                        </div>
                                        <div class="col-md-4">
                                            <div class="text-center">
                                                <h4 class="text-warning">${status.statistics.total_memory_summaries}</h4>
                                                <small>記憶摘要</small>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">關閉</button>
                        </div>
                    </div>
                </div>
            </div>
        `;

        // 移除舊的模態框
        const oldModal = document.getElementById('systemStatusModal');
        if (oldModal) {
            oldModal.remove();
        }

        // 添加新的模態框
        document.body.insertAdjacentHTML('beforeend', modalHtml);
        
        // 顯示模態框
        const modal = new bootstrap.Modal(document.getElementById('systemStatusModal'));
        modal.show();
    }
}

// 頁面載入完成後初始化應用
document.addEventListener('DOMContentLoaded', () => {
    window.app = new TRPGApp();
});

// 導出供其他模塊使用
if (typeof module !== 'undefined' && module.exports) {
    module.exports = TRPGApp;
}
