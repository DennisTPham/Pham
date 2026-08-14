import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime

# Lấy thông tin bảo mật từ GitHub Secrets
TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

def send_telegram(message):
    if not TOKEN or not CHAT_ID:
        print("Chưa cấu hình Telegram Token hoặc Chat ID trong Secrets.")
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
    # Sử dụng nguồn RSS hoặc trang tin tài chính uy tín để quét thông tin nhanh
    url = "https://cafef.vn/thi-truong-chung-khoan.chn"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            print("Không truy cập được trang tin tức.")
            return

        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Quét các tiêu đề bài viết trên trang
        articles = soup.find_all('h3', class_='title_news') or soup.find_all('li')
        
        # Danh sách từ khóa hành động cần bắt
        action_keywords = ["thoái vốn", "đấu giá", "chào bán", "giảm tỷ lệ", "cổ phần hóa", "chuyển nhượng vốn"]
        # Danh sách mã hoặc tổ chức cần theo dõi đặc biệt
        target_entities = ["acv", "bsr", "gvr", "ntp", "plx", "hvn", "pow", "scic", "ủy ban quản lý vốn"]

        alert_count = 0
        for item in articles[:30]: # Kiểm tra 30 tin mới nhất
            link_tag = item.find('a')
            if not link_tag:
                continue
                
            title = link_tag.get_text(strip=True).lower()
            link = link_tag.get('href', '')
            if link and not link.startswith('http'):
                link = "https://cafef.vn" + link

            # Điều kiện lọc: Phải chứa từ khóa hành động VÀ liên quan đến mục tiêu
            has_action = any(kw in title for kw in action_keywords)
            has_entity = any(ent in title for ent in target_entities) or has_action

            if has_action and has_entity:
                msg = f"🚨 *PHÁT HIỆN TIN THOÁI VỐN/ĐẤU GIÁ*\n\n📌 *Tiêu đề:* {link_tag.get_text(strip=True)}\n🔗 [Xem chi tiết tại đây]({link})\n⏰ _{datetime.now().strftime('%H:%M - %d/%m/%Y')}_"
                
                # Gửi thông báo qua Telegram
                send_telegram(msg)
                alert_count += 1
                if alert_count >= 3: # Giới hạn tối đa 3 tin mỗi lần chạy để tránh spam
                    break

    except Exception as e:
        print(f"Lỗi khi crawl dữ liệu: {e}")

if __name__ == "__main__":
    check_news()
