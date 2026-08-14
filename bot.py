import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime

TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

def send_telegram(message):
    if not TOKEN or not CHAT_ID:
        return
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        print(f"Lỗi gửi Telegram: {e}")

def check_news():
    url = "https://cafef.vn/thi-truong-chung-khoan.chn"
    headers = {"User-Agent": "Mozilla/5.0"}
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return

        soup = BeautifulSoup(response.text, 'html.parser')
        articles = soup.find_all('h3', class_='title_news') or soup.find_all('li')
        
        action_keywords = ["thoái vốn", "đấu giá", "chào bán", "giảm tỷ lệ", "cổ phần hóa", "chuyển nhượng vốn"]
        target_entities = ["acv", "bsr", "gvr", "ntp", "plx", "hvn", "pow", "scic", "ủy ban quản lý vốn"]

        alert_count = 0
        for item in articles[:30]:
            link_tag = item.find('a')
            if not link_tag:
                continue
                
            title = link_tag.get_text(strip=True).lower()
            link = link_tag.get('href', '')
            if link and not link.startswith('http'):
                link = "https://cafef.vn" + link

            has_action = any(kw in title for kw in action_keywords)
            has_entity = any(ent in title for ent in target_entities) or has_action

            if has_action and has_entity:
                msg = f"🚨 *PHÁT HIỆN TIN THOÁI VỐN/ĐẤU GIÁ*\n\n📌 *Tiêu đề:* {link_tag.get_text(strip=True)}\n🔗 [Xem chi tiết tại đây]({link})\n⏰ _{datetime.now().strftime('%H:%M - %d/%m/%Y')}_"
                send_telegram(msg)
                alert_count += 1
                if alert_count >= 3:
                    break
    except Exception as e:
        print(f"Lỗi: {e}")

if __name__ == "__main__":
    check_news()
