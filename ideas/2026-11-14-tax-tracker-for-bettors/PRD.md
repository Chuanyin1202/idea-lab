---
title: Tax Tracker for Bettors
category: fintech
tags: [tax, betting, mobile, analytics]
---

# 產品名稱
Tax Tracker for Bettors

# One-line Pitch
一款專為投注者設計的稅務追蹤應用程式，幫助用戶輕鬆計算和管理投注稅務。

# Background & Problem Statement
隨著投注市場的迅速擴張，尤其是年輕一代（Gen Z）將其視為賺錢的一種方式，投注者面臨著複雜的稅務問題。許多投注平台（如Kalshi、Polymarket、DraftKings和FanDuel）提供的稅務表格並未清楚顯示用戶的盈虧情況，導致用戶在報稅時需自行計算。此外，自今年起，用戶只能抵扣90%的損失，即使盈虧平衡，仍需繳納稅款。這使得投注者在報稅季節感到困惑和壓力。

# Target Users & Personas
- **主要用戶**: 年輕的投注者（18-35歲），特別是Gen Z，習慣於使用手機應用程式進行投注。
- **用戶角色**:
  - **新手投注者**: 對稅務知識了解不多，需簡單易用的工具來幫助計算稅務。
  - **經驗豐富的投注者**: 需要更詳細的稅務報告來輔助會計師進行報稅。

# User Pain Points
1. 無法輕易獲取投注盈虧的清晰數據。
2. 稅務計算過程繁瑣且容易出錯。
3. 缺乏針對投注者的專業稅務指導。
4. 需要向會計師提供整合的稅務資料。

# Value Proposition
提供一個簡單直觀的應用程式，幫助投注者自動計算稅務，並生成可供會計師使用的清晰報告，從而減少報稅過程中的壓力和錯誤。

# Core Use Cases & User Stories
- **用例1**: 用戶上傳投注平台的報表，應用程式自動計算盈虧並顯示應繳稅額。
  - **用戶故事**: 作為一名投注者，我希望能上傳我的投注報表，以便快速了解我需要繳納的稅款。
  
- **用例2**: 用戶查看歷史投注數據和稅務報告。
  - **用戶故事**: 作為一名經驗豐富的投注者，我希望能查看我的歷史數據，以便更好地規劃未來的投注和稅務。

# MVP Scope
## Must-have
- 支持從主要投注平台上傳報表（Kalshi、Polymarket、DraftKings、FanDuel）。
- 自動計算盈虧和應繳稅額。
- 生成可供會計師使用的稅務報告。

## Nice-to-have
- 提供稅務計算的詳細說明和指導。
- 整合用戶的歷史數據分析和趨勢報告。

# User Flow Overview
1. 用戶註冊並登錄應用程式。
2. 用戶上傳投注報表。
3. 應用程式自動計算盈虧和稅務。
4. 用戶查看計算結果和生成報告。
5. 用戶下載報告並分享給會計師。

# Basic System Architecture
- **前端**: React Native（移動應用）
- **後端**: Node.js + Express
- **數據庫**: MongoDB
- **雲存儲**: AWS S3（用於存儲上傳的報表）
- **API整合**: 各大投注平台的API（如Kalshi、DraftKings等）

# Monetization Hypothesis
- 提供免費基本功能，並針對高級功能（如詳細報告和專業稅務指導）收取訂閱費用。
- 與會計師事務所合作，提供推薦服務並收取佣金。

# Success Metrics
- 每月活躍用戶數（MAU）。
- 用戶留存率。
- 每位用戶的平均收入（ARPU）。
- 用戶上傳的報表數量。

# Risks & Assumptions
- **風險**: 競爭對手可能會推出類似功能的應用程式。
- **假設**: 用戶對於稅務計算的需求持續增長，並願意為簡化的服務支付費用。