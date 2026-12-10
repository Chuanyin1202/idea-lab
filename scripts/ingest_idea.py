#!/usr/bin/env python3
"""
IdeaBrowser Idea Ingestion Script

從 Gmail API 抓取 IdeaBrowser 每日信件，
使用 OpenAI gpt-4o-mini 生成 PRD，
並寫入 ideas/ 目錄。

使用 OAuth 2.0 認證。
"""

import os
import json
import re
import sys
import time
import base64
import argparse
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from pathlib import Path

# 載入環境變數（從 .env 檔案）
try:
    from dotenv import load_dotenv
    load_dotenv()  # 自動載入專案根目錄的 .env 檔案
except ImportError:
    pass  # 如果沒有安裝 python-dotenv，繼續執行（使用系統環境變數）

# 需要安裝的套件：
# pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client openai python-dotenv requests beautifulsoup4 lxml

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    import openai
    import requests
    from bs4 import BeautifulSoup
except ImportError as e:
    print(f"❌ 缺少必要套件: {e}")
    print("請執行: pip install -r requirements.txt")
    sys.exit(1)


# ==================== 設定 ====================

# 時區設定
TZ_TAIPEI = timezone(timedelta(hours=8))

GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
IDEABROWSER_FROM = 'notifications@mail.ideabrowser.com'
# 2026-07-28 起信件標題不再固定含 "Idea of the Day"，改用內文的段落標記辨識
IOTD_MARKER = re.compile(r'IDEA OF THE DAY', re.IGNORECASE)
IOTD_FOOTER = re.compile(r"You['’]?re receiving this email", re.IGNORECASE)
READ_ONLINE_DATE = re.compile(r'ideabrowser\.com/emails/(\d{4}-\d{2}-\d{2})')
DAILY_LOOKBACK_DAYS = 3

# 檔案路徑
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent
CREDENTIALS_FILE = PROJECT_ROOT / 'credentials.json'
TOKEN_FILE = PROJECT_ROOT / 'token.json'

# OpenAI 設定
OPENAI_MODEL = 'gpt-4o-mini'
OPENAI_TEMPERATURE = 0.4
OPENAI_MAX_TOKENS = 4000

# 重試設定
MAX_RETRIES_GMAIL = 3
MAX_RETRIES_OPENAI = 2
RETRY_DELAY = 5  # 秒


# ==================== 工具函式 ====================

def slugify(text: str) -> str:
    """將文字轉換為適合檔名的 slug"""
    s = re.sub(r'[^a-zA-Z0-9]+', '-', text).strip('-').lower()
    return s[:50] or "idea"  # 限制長度


def today_str() -> str:
    """取得今天日期字串 (YYYY-MM-DD, 台灣時區)"""
    return datetime.now(TZ_TAIPEI).strftime("%Y-%m-%d")


def ensure_dir(path: str):
    """確保目錄存在"""
    os.makedirs(path, exist_ok=True)


def log(msg: str):
    """帶時間戳記的日誌"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {msg}")


# ==================== OAuth 2.0 認證 ====================

def get_credentials(force_reauth: bool = False) -> Credentials:
    """
    取得 Gmail API credentials

    Args:
        force_reauth: 強制重新授權

    Returns:
        Google OAuth 2.0 credentials
    """
    creds = None

    # 嘗試從 token.json 載入
    if TOKEN_FILE.exists() and not force_reauth:
        try:
            creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), GMAIL_SCOPES)
            log(f"✅ 從 token.json 載入憑證")
        except Exception as e:
            log(f"⚠️  載入 token.json 失敗: {e}")
            creds = None

    # 如果憑證不存在或失效，嘗試更新
    if creds and creds.expired and creds.refresh_token:
        try:
            log("🔄 Token 已過期，嘗試更新...")
            creds.refresh(Request())
            log("✅ Token 更新成功")
        except Exception as e:
            log(f"❌ Token 更新失敗: {e}")
            creds = None

    # 如果仍無有效憑證，執行 OAuth flow
    if not creds or not creds.valid:
        if not CREDENTIALS_FILE.exists():
            log(f"❌ 找不到 credentials.json: {CREDENTIALS_FILE}")
            log("請先設定 OAuth 2.0 憑證")
            sys.exit(1)

        try:
            log("🔐 啟動 OAuth 2.0 授權流程...")
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE), GMAIL_SCOPES
            )

            # 嘗試使用本機伺服器（適合桌面環境）
            try:
                creds = flow.run_local_server(port=0)
                log("✅ 授權成功（本機伺服器模式）")
            except Exception as e:
                # 如果失敗，使用 console 模式（適合無頭環境）
                log(f"⚠️  本機伺服器模式失敗: {e}")
                log("🔄 切換到 console 模式...")
                creds = flow.run_console()
                log("✅ 授權成功（console 模式）")

        except Exception as e:
            log(f"❌ OAuth 授權失敗: {e}")
            sys.exit(1)

        # 儲存 token 供下次使用
        try:
            with open(TOKEN_FILE, 'w') as token:
                token.write(creds.to_json())
            log(f"✅ Token 已儲存到: {TOKEN_FILE}")
        except Exception as e:
            log(f"⚠️  無法儲存 token: {e}")

    return creds


def load_credentials_from_env() -> Credentials:
    """
    從環境變數載入憑證（適合 GitHub Actions）

    環境變數：
    - GMAIL_TOKEN_JSON: token.json 的 Base64 編碼內容
    """
    token_b64 = os.getenv('GMAIL_TOKEN_JSON')

    if not token_b64:
        log("❌ 找不到環境變數 GMAIL_TOKEN_JSON")
        log("請在 GitHub Secrets 中設定此變數")
        sys.exit(1)

    try:
        token_json = base64.b64decode(token_b64).decode('utf-8')
        token_data = json.loads(token_json)
        creds = Credentials.from_authorized_user_info(token_data, GMAIL_SCOPES)
        log("✅ 從環境變數載入憑證")
        return creds
    except Exception as e:
        log(f"❌ 解析環境變數憑證失敗: {e}")
        sys.exit(1)


def get_gmail_service(use_env: bool = False, force_reauth: bool = False):
    """
    建立 Gmail API service

    Args:
        use_env: 是否從環境變數讀取（GitHub Actions 模式）
        force_reauth: 強制重新授權
    """
    if use_env:
        creds = load_credentials_from_env()
    else:
        creds = get_credentials(force_reauth)

    service = build('gmail', 'v1', credentials=creds)
    return service


# ==================== Gmail API 搜尋 ====================

def list_ideabrowser_message_ids(service, after_date: str, before_date: Optional[str] = None) -> list:
    """
    列出寄件者為 IdeaBrowser 的信件 ID（舊到新）

    Args:
        after_date: YYYY/MM/DD
        before_date: YYYY/MM/DD（不含當天），可省略
    """
    query = f'from:{IDEABROWSER_FROM} after:{after_date}'
    if before_date:
        query += f' before:{before_date}'
    log(f"🔍 搜尋條件: {query}")

    ids, page_token = [], None
    while True:
        results = service.users().messages().list(
            userId='me', q=query, pageToken=page_token, maxResults=200
        ).execute()
        ids += [m['id'] for m in results.get('messages', [])]
        page_token = results.get('nextPageToken')
        if not page_token:
            break

    ids.reverse()  # Gmail 回傳新到舊，改成舊到新
    log(f"📬 找到 {len(ids)} 封信")
    return ids


def fetch_email(service, msg_id: str) -> Optional[Dict[str, Any]]:
    """取得單封信件內容與發刊日期"""
    message = service.users().messages().get(userId='me', id=msg_id, format='full').execute()
    payload = message['payload']
    headers = {h['name']: h['value'] for h in payload['headers']}
    body = extract_email_body(payload)

    # 發刊日期：優先用「Read online」網址裡的日期，否則用收信時間（UTC）
    m = READ_ONLINE_DATE.search(body)
    if m:
        issue_date = m.group(1)
    else:
        issue_date = datetime.fromtimestamp(int(message['internalDate']) / 1000, timezone.utc).strftime("%Y-%m-%d")

    log(f"📧 {issue_date} | {headers.get('Subject', '')}")
    return {
        'subject': headers.get('Subject', ''),
        'from': headers.get('From', ''),
        'date': headers.get('Date', ''),
        'issue_date': issue_date,
        'body': body,
        'message_id': msg_id,
    }


def extract_iotd_section(body: str) -> Optional[str]:
    """
    取出「IDEA OF THE DAY」段落到頁尾之間的內容
    新版信件前面還有新聞、工具等段落，只留點子本身避免 PRD 寫錯主題
    """
    m = IOTD_MARKER.search(body)
    if not m:
        return None
    section = body[m.start():]
    footer = IOTD_FOOTER.search(section)
    if footer:
        section = section[:footer.start()]
    return section.strip()


def extract_email_body(payload) -> str:
    """從信件 payload 中提取內容（遞迴處理巢狀 multipart，優先 plain text）"""
    def find(part, mime):
        if part.get('mimeType') == mime and part.get('body', {}).get('data'):
            return base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', 'ignore')
        for sub in part.get('parts', []) or []:
            found = find(sub, mime)
            if found:
                return found
        return ''

    body = find(payload, 'text/plain')
    if not body:
        html = find(payload, 'text/html')
        body = BeautifulSoup(html, 'lxml').get_text('\n') if html else ''

    # 去掉預覽文字用的零寬字元
    body = re.sub(r'[\u200b-\u200f\u034f\u00ad\ufeff]', '', body)
    return body.strip()


def fetch_ideabrowser_daily_idea(timeout: int = 15) -> Optional[str]:
    """
    直接抓取 IdeaBrowser 首頁的當天 featured idea

    Args:
        timeout: 請求超時時間（秒）

    Returns:
        首頁完整內容或 None
    """
    url = "https://www.ideabrowser.com/"

    try:
        log(f"🌐 抓取 IdeaBrowser 首頁: {url}")

        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }

        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'lxml')

        # 移除 script 和 style 標籤
        for script in soup(['script', 'style', 'nav', 'footer', 'header']):
            script.decompose()

        # 提取主要內容
        # IdeaBrowser 使用 id="main-wrapper" 或 id="first-section"
        main_content = (
            soup.find('div', id='main-wrapper') or
            soup.find('div', id='first-section') or
            soup.find('article') or
            soup.find('main') or
            soup.find('div', class_=re.compile(r'content|article|post|idea', re.I))
        )

        if main_content:
            text = main_content.get_text(separator='\n', strip=True)
        else:
            # 降級為整個 body
            text = soup.body.get_text(separator='\n', strip=True) if soup.body else soup.get_text(separator='\n', strip=True)

        # 清理多餘空行
        text = re.sub(r'\n\s*\n+', '\n\n', text)

        log(f"✅ 抓取成功 (長度: {len(text)} 字元)")
        return text

    except requests.Timeout:
        log(f"⚠️  請求超時 ({timeout}秒)")
        return None
    except requests.RequestException as e:
        log(f"⚠️  網路請求失敗: {e}")
        return None
    except Exception as e:
        log(f"⚠️  解析網頁失敗: {e}")
        return None


# ==================== OpenAI API ====================

def generate_prd_with_openai(email_summary: str, full_analysis: Optional[str] = None, retry: int = 0) -> Optional[str]:
    """
    使用 OpenAI gpt-4o-mini 生成 PRD

    Args:
        email_summary: 從 email 提取的摘要內容
        full_analysis: 從網頁抓取的完整分析（可選）
        retry: 當前重試次數

    Returns:
        生成的 PRD Markdown 或 None
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        log("❌ 找不到 OPENAI_API_KEY 環境變數")
        return None

    client = openai.OpenAI(api_key=api_key)

    # 組合內容
    if full_analysis:
        idea_content = f"""**Email 摘要**:
{email_summary}

---

**完整分析**:
{full_analysis}
"""
    else:
        idea_content = email_summary

    prompt = f"""你是一位資深產品經理。

請根據以下創業點子，撰寫一份完整的產品需求文件（PRD）。

**輸出格式**: Markdown with YAML Frontmatter

**重要**: 文件必須以 YAML frontmatter 開頭（不要用程式碼區塊包裝）

**正確的 Frontmatter 格式**（直接從第一行開始）:
---
title: [產品名稱，英文，簡短]
category: [單一分類，例如: ai, fintech, healthtech, edtech, marketplace, saas, productivity, social, entertainment, hardware, logistics 等]
tags: [2-5個標籤，描述產品屬性，例如: ai, automation, b2b, mobile, analytics]
---

**必須包含的 Markdown 章節**:
1. 產品名稱
2. One-line Pitch
3. Background & Problem Statement
4. Target Users & Personas
5. User Pain Points
6. Value Proposition
7. Core Use Cases & User Stories
8. MVP Scope (Must-have vs Nice-to-have)
9. User Flow Overview
10. Basic System Architecture
11. Monetization Hypothesis
12. Success Metrics
13. Risks & Assumptions

**注意事項**:
- **文件第一行必須是 `---`**，不要在前面加任何內容（包括 ```yaml）
- Frontmatter 內容用英文，正文用繁體中文
- 內容具體、可執行
- MVP Scope 要明確區分 Must-have 和 Nice-to-have
- System Architecture 要包含技術棧建議
- 如果提供了完整分析，請充分利用其中的市場洞察、競品分析、技術建議等資訊
- category 和 tags 要準確反映產品的核心屬性

---

**Idea 內容**:
{idea_content}

請開始撰寫 PRD (記得以 YAML frontmatter 開頭):
"""

    try:
        log(f"🤖 呼叫 OpenAI API (model: {OPENAI_MODEL}, retry: {retry}/{MAX_RETRIES_OPENAI})")

        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "你是一位經驗豐富的產品經理，擅長撰寫清晰、可執行的產品需求文件。"},
                {"role": "user", "content": prompt}
            ],
            temperature=OPENAI_TEMPERATURE,
            max_tokens=OPENAI_MAX_TOKENS,
        )

        prd = response.choices[0].message.content.strip()

        log(f"✅ PRD 生成完成 (長度: {len(prd)} 字元)")
        log(f"   使用 tokens: {response.usage.total_tokens}")

        return prd

    except openai.RateLimitError as e:
        log(f"⚠️  OpenAI API 達到速率限制: {e}")
        if retry < MAX_RETRIES_OPENAI:
            log(f"   {RETRY_DELAY} 秒後重試...")
            time.sleep(RETRY_DELAY)
            return generate_prd_with_openai(email_summary, full_analysis, retry + 1)
        return None

    except openai.APIError as e:
        log(f"❌ OpenAI API 錯誤: {e}")
        if retry < MAX_RETRIES_OPENAI:
            log(f"   {RETRY_DELAY} 秒後重試...")
            time.sleep(RETRY_DELAY)
            return generate_prd_with_openai(email_summary, full_analysis, retry + 1)
        return None

    except Exception as e:
        log(f"❌ 生成 PRD 時發生錯誤: {e}")
        return None


# ==================== 檔案操作 ====================

def extract_metadata_from_content(content: str, email_data: Dict[str, Any]) -> Dict[str, Any]:
    """從 PRD 內容中提取 metadata (優先解析 YAML frontmatter)"""

    title = "Untitled Idea"
    category = "general"
    tags = ["mvp"]

    # 嘗試解析 YAML frontmatter
    frontmatter_match = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)

    if frontmatter_match:
        # 找到 frontmatter，解析它
        frontmatter = frontmatter_match.group(1)

        # 提取 title
        title_match = re.search(r'^title:\s*(.+)$', frontmatter, re.MULTILINE)
        if title_match:
            title = title_match.group(1).strip()

        # 提取 category
        category_match = re.search(r'^category:\s*(.+)$', frontmatter, re.MULTILINE)
        if category_match:
            category = category_match.group(1).strip()

        # 提取 tags (支援 [tag1, tag2] 或 YAML list 格式)
        tags_match = re.search(r'^tags:\s*\[([^\]]+)\]', frontmatter, re.MULTILINE)
        if tags_match:
            tags_str = tags_match.group(1)
            tags = [t.strip().strip('"').strip("'") for t in tags_str.split(',')]
        else:
            # 嘗試 YAML list 格式
            tags_list = re.findall(r'^\s*-\s*(.+)$', frontmatter, re.MULTILINE)
            if tags_list:
                tags = [t.strip() for t in tags_list]
            else:
                # 也支援沒有方括號的 tags: a, b, c
                plain_match = re.search(r'^tags:\s*(\S.*)$', frontmatter, re.MULTILINE)
                if plain_match:
                    tags = [t.strip().strip('"').strip("'") for t in plain_match.group(1).split(',') if t.strip()]

        log(f"📋 從 frontmatter 解析 metadata: title={title}, category={category}, tags={tags}")

    else:
        # 沒有 frontmatter，退回舊邏輯
        log("⚠️  未找到 YAML frontmatter，使用舊邏輯提取 metadata")

        # 從 "## 產品名稱" 區塊提取
        product_name_match = re.search(r'##\s*產品名稱\s*\n\s*(.+)', content, re.MULTILINE)
        if product_name_match:
            title = product_name_match.group(1).strip()
        else:
            # 從第一行提取（回退方案）
            first_line = content.split('\n')[0]
            title_match = re.search(r'#\s*(.+)', first_line)
            if title_match:
                title = title_match.group(1).strip()
                if title in ['產品需求文件 (PRD)', 'PRD', 'Product Requirements Document']:
                    title = "Untitled Idea"

        # 簡單分類（保持向後兼容）
        category = "general"
        tags = ["mvp", "general"]

    return {
        "date": email_data['issue_date'],
        "title": title,
        "source": "ideabrowser",
        "email_id": email_data.get('message_id'),
        "category": category,
        "tags": tags,
        "status": "new"
    }


def processed_email_ids() -> set:
    """從 ideas/*/meta.json 收集已處理過的信件 ID"""
    ids = set()
    for meta_path in (PROJECT_ROOT / 'ideas').glob('*/meta.json'):
        try:
            email_id = json.loads(meta_path.read_text(encoding='utf-8')).get('email_id')
            if email_id:
                ids.add(email_id)
        except Exception:
            pass
    return ids


def write_idea_files(prd: str, email_data: Dict[str, Any]) -> bool:
    """
    將 PRD 和 metadata 寫入檔案

    Returns:
        是否成功寫入
    """
    try:
        # 提取 metadata
        meta = extract_metadata_from_content(prd, email_data)

        # 建立目錄
        date_str = meta['date']
        slug = slugify(meta['title'])
        base_dir = f"ideas/{date_str}-{slug}"

        # 檢查是否已存在
        if os.path.exists(base_dir):
            log(f"⚠️  目錄已存在: {base_dir}")
            log(f"   跳過以避免覆蓋")
            return True

        ensure_dir(base_dir)
        log(f"📁 建立目錄: {base_dir}")

        # 寫入 PRD.md
        prd_path = f"{base_dir}/PRD.md"
        with open(prd_path, "w", encoding="utf-8") as f:
            f.write(prd)
        log(f"✍️  寫入 PRD: {prd_path}")

        # 寫入 meta.json
        meta_path = f"{base_dir}/meta.json"
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        log(f"✍️  寫入 metadata: {meta_path}")

        # 更新 SUMMARY.md
        update_summary(meta, base_dir)

        log(f"✅ 成功新增 idea: {meta['title']}")
        return True

    except Exception as e:
        log(f"❌ 寫入檔案時發生錯誤: {e}")
        return False


def update_summary(meta: Dict[str, Any], idea_path: str):
    """更新 SUMMARY.md"""
    summary_path = "SUMMARY.md"

    # 如果檔案不存在，建立標題列
    if not os.path.exists(summary_path):
        with open(summary_path, "w", encoding="utf-8") as f:
            f.write("# Idea Summary\n\n")
            f.write("| Date       | Title | Category | Tags |\n")
            f.write("|------------|-------|----------|------|\n")
        log(f"📝 建立 SUMMARY.md")

    # 新增一行
    tags_str = ", ".join(meta["tags"])
    prd_link = f"{idea_path}/PRD.md"
    line = f"| {meta['date']} | [{meta['title']}]({prd_link}) | {meta['category']} | {tags_str} |\n"

    with open(summary_path, "a", encoding="utf-8") as f:
        f.write(line)

    log(f"📝 更新 SUMMARY.md")


# ==================== 主流程 ====================

def main():
    """主流程"""
    parser = argparse.ArgumentParser(description='IdeaBrowser Idea Ingestion Script')
    parser.add_argument('--auth', action='store_true', help='執行 OAuth 授權流程')
    parser.add_argument('--reauth', action='store_true', help='強制重新授權')
    parser.add_argument('--env', action='store_true', help='從環境變數讀取憑證（GitHub Actions 模式）')
    parser.add_argument('--since', help='補收此日期之後的信（YYYY/MM/DD）；不給則只看最近幾天')
    parser.add_argument('--before', help='只收此日期之前的信（YYYY/MM/DD，不含當天）')
    args = parser.parse_args()

    os.chdir(PROJECT_ROOT)  # ideas/ 與 SUMMARY.md 一律寫在專案根目錄

    log("=" * 60)
    log("🚀 IdeaBrowser Idea Ingestion Script")
    log("=" * 60)

    # 如果只是授權，執行後結束
    if args.auth or args.reauth:
        log("\n🔐 執行 OAuth 2.0 授權...")
        try:
            get_credentials(force_reauth=True)
            log("\n✅ 授權完成！")
            log(f"Token 已儲存到: {TOKEN_FILE}")
            log("\n下次執行時將自動使用此 token")
        except Exception as e:
            log(f"\n❌ 授權失敗: {e}")
            sys.exit(1)
        return

    # 1. 連接 Gmail API
    log("\n📬 Step 1: 連接 Gmail API")
    try:
        gmail_service = get_gmail_service(use_env=args.env)
    except Exception as e:
        log(f"❌ 無法建立 Gmail service: {e}")
        sys.exit(1)

    # 2. 搜尋信件（只看寄件者，不看標題）
    log("\n📧 Step 2: 搜尋 IdeaBrowser 信件")
    backfill = bool(args.since)
    after_date = args.since or (datetime.now(timezone.utc) - timedelta(days=DAILY_LOOKBACK_DAYS)).strftime("%Y/%m/%d")
    msg_ids = list_ideabrowser_message_ids(gmail_service, after_date, args.before)

    if not msg_ids:
        # 連續幾天都沒信，代表來源斷了，讓排程失敗才會有人收到通知
        log(f"\n❌ {after_date} 之後找不到任何 IdeaBrowser 信件，請確認訂閱或寄件者是否改變")
        sys.exit(1)

    done = processed_email_ids()
    pending = [i for i in msg_ids if i not in done]
    log(f"   已收錄 {len(msg_ids) - len(pending)} 封，待處理 {len(pending)} 封")

    failures = 0
    has_idea = len(msg_ids) > len(pending)  # 已收錄過的信都有點子段落
    for msg_id in pending:
        try:
            email_data = fetch_email(gmail_service, msg_id)
        except Exception as e:
            log(f"❌ 讀取信件失敗 {msg_id}: {e}")
            failures += 1
            continue

        section = extract_iotd_section(email_data['body'])
        if not section:
            # 偶爾的公告信沒有點子段落，不算失敗；整段期間都沒有才報錯（見迴圈後）
            log(f"⚠️  信件內找不到「IDEA OF THE DAY」段落，略過: {email_data['subject']}")
            continue
        has_idea = True

        # 首頁只有當天一個點子：補舊信或一次處理多封時不抓，避免把不同點子混進 PRD
        full_analysis = fetch_ideabrowser_daily_idea() if (not backfill and len(pending) == 1) else None

        idea_text = ("（以下開頭「IDEA OF THE DAY」之後的第一個點子就是要寫 PRD 的對象；"
                     "後面若出現其他新聞、趨勢或工具段落，請忽略）\n\n" + section)
        prd = generate_prd_with_openai(idea_text, full_analysis)
        if not prd:
            log("❌ PRD 生成失敗")
            failures += 1
            continue

        if not write_idea_files(prd, email_data):
            failures += 1

    if not has_idea:
        log(f"\n❌ {after_date} 之後的信都找不到「IDEA OF THE DAY」段落，信件格式可能又改了")
        sys.exit(1)

    if failures:
        log(f"\n❌ 有 {failures} 封處理失敗")
        sys.exit(1)

    log("\n" + "=" * 60)
    log("✅ 完成！")
    log("=" * 60)


if __name__ == "__main__":
    main()
