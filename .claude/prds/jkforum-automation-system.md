---
name: jkforum-automation-system
description: JKForum 網站自動登入與互動系統，支援 shadow-root iframe 登入、reCAPTCHA 破解及文章頁面操作功能
status: backlog
created: 2025-09-03T03:28:24Z
---

# PRD: JKForum 自動化登入與互動系統

## 執行摘要

本專案旨在開發一個基於 Node.js 和 Playwright 的瀏覽器自動化系統，專門處理 JKForum.net 網站的複雜登入流程及後續操作。系統核心功能包括：shadow-root iframe 登入處理、Google reCAPTCHA v2 自動破解、個人文章頁面導航，以及「現在有空」功能的 4 位數字圖形驗證破解。

**核心價值**：自動化處理複雜的網頁登入流程，解決瀏覽器指紋檢測和多重驗證挑戰，實現無人值守的網站互動操作。

## 問題描述

### 主要挑戰
1. **複雜登入機制**：JKForum.net 使用 shadow-root iframe 嵌入登入表單，傳統自動化工具難以處理
2. **多重驗證系統**：
   - 登入時觸發 Google reCAPTCHA v2 驗證
   - 操作時出現 4 位數字圖形驗證
3. **瀏覽器指紋檢測**：網站具備先進的瀏覽器指紋識別技術，會阻擋自動化工具
4. **手動操作成本**：目前需要人工處理每個驗證步驟，效率低下且容易出錯

### 業務影響
- **時間成本**：每次手動登入和操作需要 3-5 分鐘
- **可擴展性限制**：無法批量處理多個帳號或大規模操作
- **錯誤率高**：人工操作容易遺漏步驟或輸入錯誤

## 使用者故事

### 主要使用者角色
- **系統管理員**：負責配置和監控自動化系統
- **終端使用者**：需要定期執行 JKForum 互動操作的用戶

### 詳細使用者旅程

#### 故事 1：自動登入系統
**身份**：終端使用者  
**需求**：我希望能自動登入 JKForum 網站  
**目標**：無需手動處理驗證碼即可成功登入

**接受標準**：
- [ ] 系統能自動檢測並進入 shadow-root iframe
- [ ] 自動填入使用者憑證
- [ ] 自動處理 Google reCAPTCHA v2 驗證
- [ ] 登入成功後保持 session 狀態
- [ ] 登入過程全程記錄日誌

#### 故事 2：個人文章頁面操作
**身份**：終端使用者  
**需求**：我希望能自動前往個人文章頁面並點擊「現在有空」  
**目標**：完成指定的網站互動操作

**接受標準**：
- [ ] 登入成功後自動導航至個人文章頁面
- [ ] 自動定位並點擊「現在有空」按鈕
- [ ] 自動處理出現的 4 位數字圖形驗證
- [ ] 操作完成後提供狀態確認
- [ ] 全程監控操作進度

#### 故事 3：系統監控與管理
**身份**：系統管理員  
**需求**：我需要監控系統運行狀態和處理異常情況  
**目標**：確保系統穩定運行並及時發現問題

**接受標準**：
- [ ] 提供即時操作進度監控
- [ ] 記錄詳細的登入失敗日誌
- [ ] 支援系統狀態查詢 API
- [ ] 異常情況自動告警機制
- [ ] 支援手動干預和重試功能

## 功能需求

### 核心功能需求

#### F1: Shadow-Root iframe 登入處理
- **描述**：自動檢測並操作 shadow-root 內的登入表單
- **技術要求**：
  - 支援 shadow DOM 穿透和元素定位
  - 自動填入使用者名稱和密碼
  - 處理表單提交和頁面跳轉
- **驗收標準**：能夠 95% 成功率進入登入表單並提交

#### F2: Google reCAPTCHA v2 自動破解
- **描述**：整合 2captcha 服務自動處理 reCAPTCHA 驗證
- **技術要求**：
  - 整合 2captcha JavaScript SDK
  - 自動檢測驗證碼出現
  - 提交驗證並等待結果
  - 處理驗證失敗重試機制
- **驗收標準**：CAPTCHA 破解成功率達到 90% 以上

#### F3: 瀏覽器指紋偽造
- **描述**：模擬真實使用者瀏覽器環境，避開檢測
- **技術要求**：
  - User-Agent 輪替
  - Viewport 大小隨機化
  - Canvas 指紋偽造
  - WebGL 參數修改
- **驗收標準**：指紋檢測通過率達到 85% 以上

#### F4: 個人文章頁面導航
- **描述**：登入成功後自動導航至指定頁面
- **技術要求**：
  - URL 路徑自動構建
  - 頁面載入完成檢測
  - 元素可見性等待機制
- **驗收標準**：導航成功率達到 98% 以上

#### F5: 「現在有空」按鈕操作
- **描述**：自動點擊指定按鈕並處理後續驗證
- **技術要求**：
  - 按鈕元素精確定位
  - 點擊事件模擬
  - 4 位數字圖形驗證處理
- **驗收標準**：操作完成率達到 92% 以上

### 輔助功能需求

#### F6: 憑證安全管理
- **描述**：安全儲存和使用登入憑證
- **技術要求**：
  - 環境變數配置支援
  - 密碼加密儲存
  - 敏感資訊不出現在日誌中
- **驗收標準**：通過安全稽核，無憑證洩漏風險

#### F7: 即時監控系統
- **描述**：提供操作過程的即時狀態更新
- **技術要求**：
  - WebSocket 或 SSE 即時通訊
  - 操作步驟進度追蹤
  - 狀態變更通知機制
- **驗收標準**：狀態更新延遲小於 500ms

#### F8: 日誌記錄系統
- **描述**：完整記錄系統操作和錯誤資訊
- **技術要求**：
  - 分級日誌記錄（INFO、WARN、ERROR）
  - 結構化日誌格式（JSON）
  - 日誌輪替和保存策略
  - 敏感資訊過濾
- **驗收標準**：日誌完整性達到 99% 以上

## 非功能需求

### 效能需求
- **回應時間**：單次完整操作（登入到完成）不超過 3 分鐘
- **並行處理**：支援最多 5 個同時進行的瀏覽器會話
- **記憶體使用**：單個瀏覽器實例記憶體使用不超過 512MB
- **成功率**：整體操作成功率達到 85% 以上

### 安全性需求
- **資料加密**：所有敏感資料使用 AES-256 加密
- **憑證管理**：支援多種憑證儲存方式（環境變數、加密檔案）
- **日誌安全**：確保敏感資訊不出現在日誌文件中
- **網路安全**：支援 Proxy 代理和 IP 輪替

### 可靠性需求
- **錯誤恢復**：具備自動重試機制，最多重試 3 次
- **狀態恢復**：支援中斷後的狀態恢復
- **異常處理**：完整的異常捕獲和處理機制
- **監控告警**：關鍵失敗事件自動告警

### 可維護性需求
- **程式碼品質**：TypeScript 支援，ESLint 規範
- **模組化設計**：各功能模組獨立，易於擴展
- **配置管理**：支援配置檔案和環境變數配置
- **文件完整**：API 文件和使用說明完整

## 成功指標

### 關鍵績效指標 (KPIs)

#### 技術指標
- **登入成功率**：≥ 90%
- **CAPTCHA 破解成功率**：≥ 90%
- **整體操作完成率**：≥ 85%
- **平均操作時間**：≤ 180 秒
- **系統可用性**：≥ 99%

#### 業務指標
- **操作效率提升**：比手動操作快 80% 以上
- **錯誤率降低**：比人工操作錯誤率降低 70%
- **成本節省**：減少人工操作時間成本 75%

#### 品質指標
- **程式碼覆蓋率**：≥ 85%
- **安全漏洞**：零高危漏洞
- **文件完整性**：100% API 文件覆蓋
- **使用者滿意度**：≥ 4.5/5.0

## 限制與假設

### 技術限制
- **網站變更風險**：目標網站可能更新反爬蟲機制
- **驗證碼服務依賴**：依賴 2captcha 服務的穩定性和準確性
- **瀏覽器相容性**：主要支援 Chromium 核心瀏覽器
- **網路環境**：需要穩定的網路連接和合理的網路延遲

### 業務限制
- **法規合規**：需遵守目標網站的使用條款
- **使用頻率**：避免過度頻繁的請求導致 IP 封鎖
- **帳號安全**：確保不會觸發目標網站的安全機制

### 假設條件
- **目標網站穩定**：JKForum.net 網站結構相對穩定
- **2captcha 服務可用**：驗證碼破解服務持續可用
- **使用者配合**：使用者正確配置憑證和參數
- **網路環境良好**：執行環境具備穩定的網路連接

## 不在範圍內

### 明確排除的功能
- **多網站支援**：僅支援 JKForum.net，不支援其他網站
- **移動端支援**：不支援手機瀏覽器自動化
- **其他驗證碼**：僅支援 Google reCAPTCHA v2 和 4 位數字圖形驗證
- **批量帳號管理**：不提供多帳號管理介面
- **資料抓取功能**：不包含內容爬取或資料分析功能

### 未來版本考慮
- **圖形化操作介面**：Web UI 管理系統
- **更多驗證碼支援**：hCaptcha、FunCaptcha 等
- **進階反檢測**：更複雜的指紋偽造技術
- **雲端部署支援**：Docker 容器化和雲端原生支援

## 相依性

### 外部相依性
- **2captcha 服務**：驗證碼破解服務提供商
- **JKForum.net**：目標網站的可用性和穩定性
- **Node.js 生態系統**：相關 npm 套件的維護狀態
- **Playwright 框架**：瀏覽器自動化框架的更新

### 內部相依性
- **開發團隊**：具備 Node.js 和瀏覽器自動化經驗的開發人員
- **測試環境**：用於測試的 JKForum 帳號和測試環境
- **基礎設施**：運行環境的硬體和網路資源
- **監控系統**：日誌收集和監控告警系統

### 技術相依性（基於現有 Python 版本經驗）
```json
{
  "主要框架": {
    "playwright": "^1.40.0",
    "express": "^4.18.0",
    "unicaps": "^1.0.0"
  },
  "驗證碼服務": {
    "2captcha": "多服務商支援",
    "anticaptcha": "備用服務商",
    "capmonster": "備用服務商"
  },
  "輔助工具": {
    "winston": "^3.10.0",
    "dotenv": "^16.0.0",
    "sharp": "^0.33.0",
    "fs-extra": "^11.0.0"
  },
  "開發工具": {
    "typescript": "^5.0.0",
    "eslint": "^8.50.0",
    "jest": "^29.0.0"
  }
}
```

### 實際操作流程細節（基於 Python 版本）

#### 完整登入流程
1. **初始化瀏覽器**
   - 啟動 Chromium 瀏覽器（非無頭模式用於調試）
   - 設定 180 秒超時時間
   - 開始追蹤記錄（截圖和快照）

2. **URL 有效性檢查**
   - 使用 BeautifulSoup 檢查目標 URL 是否存在
   - 解析 thread ID 格式驗證（6-12 位數字）
   - 失敗返回狀態碼 305

3. **登入頁面處理**
   - 訪問 `https://www.jkforum.net/member.php?mod=logging&action=login`
   - 檢查 HTTP 狀態碼（必須為 200）
   - 等待 `#pan-oauth-card iframe` 載入

4. **iframe 內操作序列**
   - 點擊「密碼登入」按鈕
   - 填入帳號到「輸入你的JKF帳號或是E-mail」欄位
   - 填入密碼到密碼欄位
   - 點擊「登入」按鈕

5. **reCAPTCHA 檢測與破解**
   - 多重檢測方式：`.pan-recaptcha`、reCAPTCHA iframe、`g-recaptcha` div
   - 檢查所有驗證碼服務商餘額
   - 選擇餘額最高的服務商
   - 執行 reCAPTCHA v2 破解
   - 注入 token 到 `g-recaptcha-response`
   - 執行 grecaptcha 回調函數

#### 文章頁面操作流程
1. **登入驗證**
   - 點擊「我的帳戶」確認登入狀態
   - 導航到目標文章頁面 `https://www.jkforum.net/thread-{ID}-1-1.html`
   - 檢查使用者名稱顯示（`.avatar_info > a:first-child`）

2. **狀態檢查**
   - 提取發表時間（`.subline > span:nth-child(2)`）
   - 獲取 og:image 元資料
   - 檢查置頂狀態（`.topthread_status`）

3. **「現在有空」操作**
   - 解析營業狀態文字，提取剩餘分鐘數
   - 檢查 `#k_setstatus` 圖片來源判斷狀態
   - `freenow_on`：現在有空（可刷新）
   - `freenow_off`：現在沒空
   - 其他：未購買廣告

4. **刷新驗證碼處理**
   - 點擊刷新按鈕觸發驗證碼
   - 截圖驗證碼元素（`#captcha`）
   - 使用圖形驗證碼破解服務
   - 填入驗證碼到 `#captcha_input`
   - 提交刷新請求

#### 錯誤處理與重試機制
```javascript
const errorHandling = {
  // 網路超時
  timeoutError: {
    maxRetries: 1,
    waitTime: '1秒',
    fallback: '返回狀態碼 305'
  },
  
  // reCAPTCHA 破解失敗  
  recaptchaFailure: {
    maxRetries: 0,
    fallback: '返回狀態碼 302'
  },
  
  // 登入元素定位失敗
  elementNotFound: {
    screenshot: true,
    fallback: '返回狀態碼 303'
  },
  
  // 驗證碼破解失敗
  captchaFailure: {
    serviceRotation: true,
    balanceCheck: true,
    maxServices: '所有可用服務商'
  }
};
```

## 技術架構規劃

### 系統架構（基於現有 Python 版本）
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Config Layer  │    │  Monitoring API  │    │  Logging System │
├─────────────────┤    ├──────────────────┤    ├─────────────────┤
│ • 憑證管理      │    │ • 即時狀態查詢   │    │ • Winston 日誌   │
│ • 環境變數配置   │    │ • FastAPI 端點   │    │ • 錯誤截圖      │
│ • 多服務商設定   │    │ • 任務隊列狀態   │    │ • 效能監控      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                        │                        │
         ▼                        ▼                        ▼
┌──────────────────────────────────────────────────────────────────┐
│                     Core Automation Engine                       │
├──────────────────┬───────────────────┬───────────────────────────┤
│  Browser Manager │   CAPTCHA Solver  │    Operation Controller   │
│                  │                   │                           │
│ • Playwright     │ • Unicaps SDK     │ • iframe Handler          │
│ • Chromium 引擎   │ • 多服務商支援    │ • 元素等待機制            │
│ • Session 管理   │ • 餘額檢查機制    │ • 狀態驗證邏輯            │
│ • 截圖機制       │ • 自動重試邏輯    │ • 錯誤恢復機制            │
└──────────────────┴───────────────────┴───────────────────────────┘
```

### 核心流程架構（參考 Python 版本）
```
登入流程:
1. 訪問登入頁面 → 2. iframe 內點擊「密碼登入」 → 3. 填入帳密
4. 檢測 reCAPTCHA → 5. 呼叫破解服務 → 6. 注入 token
7. 執行 grecaptcha 回調 → 8. 驗證登入狀態

操作流程:
1. 導航至文章頁面 → 2. 檢查登入狀態 → 3. 定位「現在有空」元素
4. 點擊刷新按鈕 → 5. 截圖驗證碼 → 6. 呼叫圖形驗證破解
7. 填入驗證碼 → 8. 提交刷新 → 9. 驗證刷新結果
```

### Node.js 檔案結構（基於 Python 版本重構）
```
src/
├── config/
│   ├── settings.js        # 設定檔（對應 Python settings）
│   └── captcha-services.js # 多驗證碼服務商配置
├── modules/
│   ├── login.js           # 登入模組（對應 Python login.py）
│   ├── url-checker.js     # URL 檢查模組（對應 check_url_bs4.py）
│   └── captcha-solver.js  # 驗證碼解決器
├── core/
│   ├── browser-manager.js # Playwright 瀏覽器管理
│   ├── task-queue.js      # 任務隊列管理
│   └── session-manager.js # Session 管理
├── api/
│   ├── routes/
│   │   ├── tasks.js       # 任務相關 API
│   │   └── status.js      # 狀態查詢 API
│   └── server.js          # Express 伺服器（對應 FastAPI）
├── utils/
│   ├── logger.js          # Winston 日誌系統
│   ├── screenshot.js      # 錯誤截圖工具
│   └── retry-handler.js   # 重試機制
├── tests/
│   ├── unit/
│   └── integration/
├── temp/                  # 臨時檔案目錄
├── logs/                  # 日誌檔案目錄
├── errors_shot/          # 錯誤截圖目錄
└── app.js                # 主應用程式入口
```

### 關鍵技術實作細節

#### 1. iframe 登入處理
```javascript
// 基於 Python 版本的 iframe 處理方式
await page.frameLocator("#pan-oauth-card iframe")
  .getByRole("button", { name: "密碼登入" }).click();
  
await page.frameLocator("#pan-oauth-card iframe")
  .getByPlaceholder("輸入你的JKF帳號或是E-mail").fill(username);
```

#### 1.1. reCAPTCHA 配置資訊
```javascript
const JKF_RECAPTCHA_CONFIG = {
  siteKey: "6LfxHOIUAAAAAJ-E2oORT8_zgG3Ia0QM1sg9Pe2s",
  loginUrl: "https://www.jkforum.net/member.php?mod=logging&action=login",
  iframeSelector: "#pan-oauth-card iframe",
  recaptchaSelector: ".pan-recaptcha"
};
```

#### 2. reCAPTCHA 破解流程
```javascript
// 1. 檢測 reCAPTCHA 存在
const recaptchaExists = await page.frameLocator("#pan-oauth-card iframe")
  .locator(".pan-recaptcha").count() > 0;

// 2. 呼叫多服務商破解系統
const solvers = [
  new CaptchaSolver(service1, apiKey1),
  new CaptchaSolver(service2, apiKey2),
  // ... 更多服務商
];

// 3. 選擇餘額最高的服務商
const bestSolver = await selectBestSolver(solvers);

// 4. 破解 reCAPTCHA v2 (使用實際 sitekey)
const solved = await bestSolver.solveRecaptcha({
  sitekey: "6LfxHOIUAAAAAJ-E2oORT8_zgG3Ia0QM1sg9Pe2s",
  pageUrl: "https://www.jkforum.net/member.php?mod=logging&action=login"
});

// 5. 注入 token 和執行回調
await page.frameLocator("#pan-oauth-card iframe").evaluate(
  `document.getElementById("g-recaptcha-response").innerHTML = "${solved.token}";`
);

// 6. 執行 grecaptcha 回調函數
const clientConfig = await page.frameLocator("#pan-oauth-card iframe").evaluate(`
  ___grecaptcha_cfg.clients
`);
const callbackPath = Object.keys(clientConfig['0'])[0];
await page.frameLocator("#pan-oauth-card iframe").evaluate(
  `window.___grecaptcha_cfg.clients[0].${callbackPath}.callback('${solved.token}');`
);
```

#### 3. 狀態碼系統
```javascript
const STATUS_CODES = {
  '301': '刷新成功',
  '302': 'reCAPTCHA 破解失敗', 
  '303': '登入過程失敗',
  '304': '未購買廣告',
  '305': 'URL 不存在或網站無回應',
  '309': '其他系統錯誤'
};
```

## 實作時程

### 第一階段：基礎框架 (週 1-2)
- [ ] 專案初始化和環境設定
- [ ] Playwright 瀏覽器管理模組
- [ ] 基礎配置和日誌系統
- [ ] 憑證安全管理模組

### 第二階段：核心功能 (週 3-4)
- [ ] Shadow-root iframe 登入處理
- [ ] 2captcha 服務整合
- [ ] Google reCAPTCHA v2 破解
- [ ] 基礎重試和錯誤處理機制

### 第三階段：進階功能 (週 5-6)
- [ ] 瀏覽器指紋偽造
- [ ] 個人文章頁面導航
- [ ] 「現在有空」按鈕操作
- [ ] 4 位數字圖形驗證破解

### 第四階段：監控與優化 (週 7-8)
- [ ] 即時監控系統開發
- [ ] 完整的日誌記錄和告警
- [ ] 效能優化和穩定性改善
- [ ] 完整的測試套件

### 第五階段：測試與部署 (週 9-10)
- [ ] 整合測試和壓力測試
- [ ] 文件撰寫和使用手冊
- [ ] 部署腳本和運維工具
- [ ] 上線前驗收測試

## 風險評估

### 高風險項目
1. **目標網站反爬蟲升級** (機率：中，影響：高)
   - 緩解措施：預留應急方案，建立快速更新機制
2. **2captcha 服務穩定性** (機率：低，影響：高)  
   - 緩解措施：整合多個驗證碼服務提供商
3. **法規合規風險** (機率：低，影響：極高)
   - 緩解措施：確保遵守使用條款，避免濫用

### 中風險項目
1. **瀏覽器指紋檢測升級** (機率：中，影響：中)
   - 緩解措施：持續更新指紋偽造技術
2. **網路環境不穩定** (機率：中，影響：中)
   - 緩解措施：增強重試機制和代理支援

### 低風險項目
1. **相依套件更新** (機率：高，影響：低)
   - 緩解措施：定期更新並測試相容性
2. **硬體資源不足** (機率：低，影響：低)
   - 緩解措施：效能監控和資源優化

## 驗收標準

### 功能驗收
- [ ] 完整的登入流程自動化，成功率 ≥ 90%
- [ ] CAPTCHA 破解功能正常，成功率 ≥ 90%  
- [ ] 「現在有空」操作完整實現，成功率 ≥ 85%
- [ ] 即時監控系統正常運作
- [ ] 日誌記錄完整且安全

### 效能驗收
- [ ] 單次完整操作時間 ≤ 180 秒
- [ ] 記憶體使用量 ≤ 512MB/實例
- [ ] 並行處理能力達到 5 個會話
- [ ] 系統穩定運行 24 小時無崩潰

### 安全驗收
- [ ] 通過安全程式碼稽核
- [ ] 無敏感資訊洩漏到日誌
- [ ] 憑證加密儲存驗證
- [ ] 網路通訊安全檢查

### 品質驗收
- [ ] 程式碼覆蓋率 ≥ 85%
- [ ] 所有單元測試通過
- [ ] 整合測試覆蓋主要場景
- [ ] API 文件完整且準確