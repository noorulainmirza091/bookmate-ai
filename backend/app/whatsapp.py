import httpx
from .config import settings

async def send_whatsapp(to: str, text: str):
    if not settings.whatsapp_token or not settings.whatsapp_phone_number_id:
        return
    url = f"https://graph.facebook.com/v21.0/{settings.whatsapp_phone_number_id}/messages"
    headers = {"Authorization": f"Bearer {settings.whatsapp_token}", "Content-Type": "application/json"}
    payload = {"messaging_product":"whatsapp","to":to,"type":"text","text":{"body":text[:4000]}}
    async with httpx.AsyncClient(timeout=20) as client:
        await client.post(url, headers=headers, json=payload)
