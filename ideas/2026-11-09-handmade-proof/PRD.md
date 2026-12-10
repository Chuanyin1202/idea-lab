---
title: Handmade Proof
category: marketplace
tags: [handmade, verification, qr-code, mobile, ecommerce]
---

# 產品名稱
Handmade Proof

# One-line Pitch
一個幫助手作藝術家證明其作品為手工製作的應用程式，透過照片和 QR 碼來增強消費者信任。

# Background & Problem Statement
隨著線上購物的普及，消費者對於產品來源的透明度要求越來越高。許多手作藝術家在銷售商品時，經常面臨消費者質疑其產品是否真的是手工製作的問題。根據 Baymard Institute 的調查，超過 60% 的消費者希望能夠看到產品的製作過程。為了滿足這一需求，我們提出了一個應用程式，讓手作藝術家能夠證明他們的作品是手工製作的。

# Target Users & Personas
- **手作藝術家**：希望提升產品信任度，並吸引更多顧客。
- **消費者**：對手工產品有興趣，並希望了解其製作過程以增加購買信心。

# User Pain Points
- 手作藝術家缺乏有效的方式來證明產品的手工製作性。
- 消費者在購買手工商品時經常感到不確定，擔心產品的真實性。

# Value Proposition
Handmade Proof 提供一個簡單的解決方案，讓手作藝術家能夠快速拍攝製作過程的照片或影片，並生成專屬的 QR 碼，消費者掃描後能夠查看詳細的製作過程，從而增強對產品的信任感。

# Core Use Cases & User Stories
- **使用案例 1**：手作藝術家拍攝製作過程的照片，生成 QR 碼並附在商品包裝上。  
  **用戶故事**：作為一名手作藝術家，我希望能夠展示我的製作過程，以便消費者能夠更信任我的產品。
  
- **使用案例 2**：消費者掃描 QR 碼，查看製作過程的詳細頁面。  
  **用戶故事**：作為一名消費者，我希望能夠了解我所購買的手工產品的製作過程，以便做出更明智的購買決策。

# MVP Scope (Must-have vs Nice-to-have)
- **Must-have**：
  - 拍攝和上傳照片/影片的功能
  - 生成 QR 碼的功能
  - 查看製作過程的詳細頁面
  
- **Nice-to-have**：
  - 社交分享功能，讓用戶能夠分享製作過程
  - 評價系統，讓消費者能夠對產品進行評價

# User Flow Overview
1. 手作藝術家註冊並登錄應用程式。
2. 拍攝製作過程的照片或影片。
3. 應用程式生成包含照片/影片的「製作過程」頁面。
4. 生成 QR 碼並下載。
5. 將 QR 碼附加在商品包裝上。
6. 消費者掃描 QR 碼，查看製作過程。

# Basic System Architecture
- **前端**：React Native (手機應用)
- **後端**：Node.js + Express
- **資料庫**：MongoDB
- **雲存儲**：AWS S3 (用於儲存照片/影片)
- **QR 碼生成**：使用第三方 API (如 QR Code Generator)

# Monetization Hypothesis
- 提供免費基本功能，並針對高級功能（如無限上傳、社交分享）收取訂閱費用。
- 透過廣告或合作夥伴關係增加收入。

# Success Metrics
- 每月活躍用戶數 (MAU)
- 每位用戶的平均使用次數
- QR 碼掃描次數
- 用戶滿意度調查結果

# Risks & Assumptions
- 風險：手作藝術家可能對使用新技術感到抗拒。
- 假設：消費者會因為能夠查看製作過程而增加購買意願。