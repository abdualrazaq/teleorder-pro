import os
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List

app = FastAPI(title="TeleOrder Pro")
templates = Jinja2Templates(directory="templates")

# ضع بيانات البوت الخاص بك هنا (يفضل استخدام متغيرات البيئة عند الرفع)
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "YOUR_TELEGRAM_CHAT_ID")

class OrderItem(BaseModel):
    name: str
    qty: int
    subtotal: int

class OrderRequest(BaseModel):
    name: str
    phone: str
    address: str
    items: List[OrderItem]
    total: str

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/order")
async def create_order(order: OrderRequest):
    items_text = "\n".join([f"▫️ {item.name} (×{item.qty}) — {item.subtotal:,} د.ع" for item in order.items])
    
    message = (
        f"🚨 **طلب جديد من المتجر!**\n"
        f"━━━━━━━━━━━━━━━\n"
        f"👤 **الاسم:** {order.name}\n"
        f"📱 **الهاتف:** `{order.phone}`\n"
        f"📍 **العنوان:** {order.address}\n"
        f"━━━━━━━━━━━━━━━\n"
        f"🛒 **الطلبات:**\n{items_text}\n"
        f"━━━━━━━━━━━━━━━\n"
        f"💰 **المجموع الكلي:** {order.total} د.ع"
    )

    telegram_url = f"https://telegram.org{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": ADMIN_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown",
        "reply_markup": {
            "inline_keyboard": [[
                {"text": "✅ قبول الطلب", "callback_data": "accept_order"},
                {"text": "❌ إلغاء", "callback_data": "reject_order"}
            ]]
        }
    }

    async with httpx.AsyncClient() as client:
        await client.post(telegram_url, json=payload)

    return {"status": "success"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
