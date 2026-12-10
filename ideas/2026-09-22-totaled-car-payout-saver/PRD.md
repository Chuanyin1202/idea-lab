---
title: Totaled Car Payout Saver
category: fintech
tags: [insurance, automation, b2c, valuation]
---

# 產品名稱
Totaled Car Payout Saver

# One-line Pitch
幫助車主獲得公平的保險理賠，透過即時市場數據檢驗保險公司提供的車輛估價。

# Background & Problem Statement
每年美國有200萬輛車被保險公司判定為全損，這些車主在收到保險理賠支票時，常常感到金額過低，卻缺乏有效的方式來驗證保險公司的估價。當前的流程要求車主聘請獨立評估師，這不僅費用高達500美元，還需等待一週的時間，導致大多數車主只能接受保險公司的報價。

# Target Users & Personas
- **車主**：擁有新車或二手車的個人，面臨全損理賠的情況。
- **保險顧問**：需要幫助客戶獲得公平理賠的保險專業人士。
- **二手車買家**：對車輛價值有興趣的潛在買家。

# User Pain Points
1. 無法快速獲得車輛的真實市場價值。
2. 高昂的獨立評估費用和漫長的等待時間。
3. 對保險公司的估價缺乏信任，擔心損失金錢。

# Value Proposition
提供一個便捷的線上平台，讓車主能夠上傳保險公司的估價報告，並即時獲得基於市場數據的車輛真實價值評估，幫助他們在理賠過程中獲得更多的金額。

# Core Use Cases & User Stories
1. **上傳估價報告**：作為一名車主，我希望能夠上傳我的保險估價報告，快速獲得車輛的市場價值。
2. **比較市場數據**：作為一名車主，我希望能夠查看類似車輛的當前市場價格，以便與保險公司的報價進行比較。
3. **獲得認證報告**：作為一名車主，我希望能夠購買一份經過認證的報告，以便在與保險公司交涉時使用。

# MVP Scope (Must-have vs Nice-to-have)
## Must-have
- 上傳功能：允許用戶上傳保險估價報告。
- 數據抓取：從Autotrader、Cars.com和CarGurus獲取即時市場數據。
- 車輛估價顯示：顯示用戶車輛的市場價值。

## Nice-to-have
- 認證報告購買功能：提供用戶購買經過認證的報告。
- 用戶評價系統：讓用戶對服務進行評價和反饋。
- 數據分析儀表板：提供市場趨勢和數據分析給用戶。

# User Flow Overview
1. 用戶註冊/登錄。
2. 用戶上傳保險估價報告。
3. 系統提取車輛信息並查詢市場數據。
4. 顯示車輛的市場價值和比較結果。
5. 提供購買認證報告的選項。

# Basic System Architecture
- 前端：React.js
- 後端：Node.js + Express
- 數據庫：MongoDB
- 第三方API：Autotrader API, Cars.com API, CarGurus API
- 雲存儲：AWS S3（用於存儲上傳的報告）

# Monetization Hypothesis
用戶支付99美元購買經過認證的報告，並透過提供額外的增值服務（如專業諮詢）來增加收入。

# Success Metrics
- 每月活躍用戶數（MAU）
- 用戶上傳報告的轉換率
- 認證報告的銷售數量
- 用戶滿意度評分

# Risks & Assumptions
- 風險：市場數據的準確性和更新頻率可能影響用戶信任。
- 假設：用戶願意為認證報告支付99美元，並認為這是一個合理的投資。