from datetime import date
from sqlmodel import Session, select
from .config import settings
from .models import Business, Service, Provider

SYSTEM_PROMPT = """You are BookMate, a careful universal appointment-booking receptionist.
Help customers schedule services. Ask for service, preferred date/time, and contact details.
Never claim a booking exists until the booking API confirms it. Never invent availability.
For medical, legal or financial services, schedule only; do not provide professional advice."""

def reply(session: Session, message: str, business_id: int):
    b = session.get(Business, business_id)
    services = session.exec(select(Service).where(Service.business_id == business_id, Service.active == True)).all()
    providers = session.exec(select(Provider).where(Provider.business_id == business_id, Provider.active == True)).all()
    service_text = ", ".join(f"{s.name} ({s.duration_minutes} min)" for s in services)
    if settings.openai_api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=settings.openai_api_key)
            response = client.chat.completions.create(model=settings.openai_model, temperature=0.3,
                messages=[{"role":"system","content":SYSTEM_PROMPT + f" Business: {b.name if b else 'Service provider'}. Services: {service_text}. Current date: {date.today().isoformat()}."},
                          {"role":"user","content":message}])
            return response.choices[0].message.content or "What date and time would you prefer?"
        except Exception:
            pass
    return (f"Hi! I'm BookMate for {b.name if b else 'this business'}. Available services: "
            f"{service_text or 'Please ask the business to add services'}. Which service would you like?")
