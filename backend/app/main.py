import hashlib, hmac, json
from datetime import date
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select
from .db import init_db, get_session
from .config import settings
from .models import Business, Service, Provider, Appointment, Customer
from .schemas import AppointmentCreate, ChatRequest, StatusUpdate
from .booking import available_slots, create_appointment
from .assistant import reply
from .whatsapp import send_whatsapp

app = FastAPI(title=settings.app_name, version="0.1.0", description="Universal AI appointment booking platform")
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin, "http://localhost:3000"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status":"ok","service":"BookMate AI"}

@app.get("/api/public/businesses")
def businesses(session: Session = Depends(get_session)):
    return session.exec(select(Business).where(Business.active == True)).all()

@app.get("/api/public/businesses/{business_id}/catalog")
def get_catalog(business_id: int, session: Session = Depends(get_session)):
    b = session.get(Business, business_id)
    if not b: raise HTTPException(404, "Business not found")
    services = session.exec(select(Service).where(Service.business_id == business_id, Service.active == True)).all()
    providers = session.exec(select(Provider).where(Provider.business_id == business_id, Provider.active == True)).all()
    return {"business":b,"services":services,"providers":providers}

@app.get("/api/availability")
def get_availability(business_id: int, service_id: int, date: date, provider_id: int | None = None, session: Session = Depends(get_session)):
    return available_slots(session, business_id, service_id, date, provider_id)

@app.post("/api/appointments")
def book(payload: AppointmentCreate, session: Session = Depends(get_session)):
    try:
        appointment = create_appointment(session, payload, settings.booking_mode)
        return {"appointment":appointment, "message":"Appointment request received." if appointment.status == "pending" else "Appointment confirmed."}
    except ValueError as e:
        raise HTTPException(409, str(e))

@app.get("/api/appointments")
def list_appointments(business_id: int = 1, session: Session = Depends(get_session)):
    rows = session.exec(select(Appointment).where(Appointment.business_id == business_id).order_by(Appointment.start_at)).all()
    output = []
    for a in rows:
        c, s, p = session.get(Customer, a.customer_id), session.get(Service, a.service_id), session.get(Provider, a.provider_id)
        output.append({"id":a.id,"start_at":a.start_at,"end_at":a.end_at,"status":a.status,"source":a.source,"customer":c.name if c else "","phone":c.phone if c else "","service":s.name if s else "","provider":p.name if p else ""})
    return output

@app.patch("/api/appointments/{appointment_id}/status")
def update_status(appointment_id: int, payload: StatusUpdate, session: Session = Depends(get_session)):
    if payload.status not in ["pending","confirmed","cancelled","completed"]: raise HTTPException(400, "Invalid status")
    appt = session.get(Appointment, appointment_id)
    if not appt: raise HTTPException(404, "Appointment not found")
    appt.status = payload.status
    session.add(appt); session.commit(); session.refresh(appt)
    return appt

@app.post("/api/assistant/chat")
async def chat(payload: ChatRequest, session: Session = Depends(get_session)):
    return {"reply":reply(session, payload.message, payload.business_id)}

@app.get("/whatsapp/webhook")
def verify_whatsapp(request: Request):
    params = request.query_params
    if params.get("hub.verify_token") == settings.whatsapp_verify_token and params.get("hub.mode") == "subscribe":
        return int(params.get("hub.challenge", "0"))
    raise HTTPException(403, "Webhook verification failed")

@app.post("/whatsapp/webhook")
async def whatsapp_webhook(request: Request, session: Session = Depends(get_session)):
    raw = await request.body()
    if settings.whatsapp_app_secret:
        signature = request.headers.get("X-Hub-Signature-256", "")
        expected = "sha256=" + hmac.new(settings.whatsapp_app_secret.encode(), raw, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected): raise HTTPException(403, "Invalid webhook signature")
    try:
        data = json.loads(raw)
        for entry in data.get("entry", []):
            for change in entry.get("changes", []):
                for msg in change.get("value", {}).get("messages", []):
                    sender, body = msg.get("from", ""), msg.get("text", {}).get("body", "")
                    if sender and body:
                        await send_whatsapp(sender, reply(session, body, 1))
    except Exception as e:
        print("WhatsApp webhook processing error:", str(e))
    return {"ok": True}
