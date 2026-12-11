---
title: HVAC Audit Tool
category: saas
tags: [hvac, automation, b2b, analytics]
---

# 產品名稱
HVAC Audit Tool

# One-line Pitch
為 HVAC 商業提供五天的工作量審核，幫助業主在招聘前做出明智的決策。

# Background & Problem Statement
許多 HVAC 商業面臨著調度混亂、發票延遲等問題，導致業主考慮招聘專職調度員，但這需要高達 $50K 的年薪。許多業主在招聘前未能充分了解其業務運作的現狀，可能導致不必要的開支。透過提供一個為期五天的工作量審核服務，我們能協助業主了解是否真的需要招聘新員工，或是先優化現有的工作流程。

# Target Users & Personas
- **HVAC 商業業主**：尋求提升業務效率的中小企業主，面臨招聘壓力。
- **調度員**：負責日常調度工作的員工，對於工作流程優化有需求。
- **財務經理**：關注成本控制的高層管理者，對於招聘決策有影響力。

# User Pain Points
1. 招聘新調度員的成本高昂，但現有流程可能未經優化。
2. 現有的工作管理軟體（如 ServiceTitan、Jobber）未正確設置，導致效率低下。
3. 難以追蹤業務運作的具體數據，無法做出明智的決策。

# Value Proposition
提供一個為期五天的工作量審核服務，幫助 HVAC 商業業主了解其業務運作的真實狀況，從而做出更明智的招聘決策，節省不必要的開支。

# Core Use Cases & User Stories
1. **用例一**：業主希望在招聘新調度員前了解現有流程的效率。
   - 故事：業主使用 HVAC Audit Tool 連接其業務管理系統，獲得五天的工作量審核報告，發現可以通過優化現有流程來節省成本。

2. **用例二**：業主希望獲得專業建議以改善業務運作。
   - 故事：業主在審核結束後，根據報告中的建議進行調整，並考慮是否需要招聘新員工。

# MVP Scope (Must-have vs Nice-to-have)
## Must-have
- 連接主要的業務管理系統（Jobber、ServiceTitan、QuickBooks）。
- 追蹤五天的通話、調度、發票和跟進情況。
- 提供一頁的審核報告，包含具體建議。

## Nice-to-have
- 自動化報告生成和發送功能。
- 提供進一步的業務流程優化服務（如軟體設置調整）。

# User Flow Overview
1. 業主註冊並連接其業務管理系統。
2. 系統開始追蹤五天的業務運作數據。
3. 每日進行簡短的檢查，收集反饋。
4. 完成五天後生成一頁的審核報告。
5. 業主根據報告決定是否招聘新調度員。

# Basic System Architecture
- **前端**：React.js
- **後端**：Node.js + Express
- **數據庫**：MongoDB
- **第三方 API**：集成 Jobber、ServiceTitan 和 QuickBooks 的 API。
- **雲服務**：AWS 或 Google Cloud 用於數據存儲和處理。

# Monetization Hypothesis
- 收取每次審核服務 $500 至 $1,000 的費用。
- 提供額外的業務流程優化服務，收取 $1,500 以上的費用。
- 提供月度顧問服務，收取 $4,000 的固定費用。

# Success Metrics
- 每月審核服務的訂單數量。
- 客戶滿意度調查結果。
- 客戶轉介紹率。

# Risks & Assumptions
- **風險**：業主對於使用新工具的接受度低，可能影響服務的推廣。
- **假設**：業主在招聘前願意投資於審核服務以節省長期成本。