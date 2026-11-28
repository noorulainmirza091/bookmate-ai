from datetime import datetime, timedelta, time
from sqlmodel import Session, select
from .models import Service, Provider, AvailabilityRule, Appointment, Customer, Business

def available_slots(session: Session, business_id: int, service_id: int, day, provider_id: int | None = None):
    service = session.get(Service, service_id)
    if not service or service.business_id != business_id or not service.active:
        return []
    providers = session.exec(select(Provider).where(Provider.business_id == business_id, Provider.active == True)).all()
    slots = []
    for provider in providers:
        if provider_id and provider.id != provider_id:
            continue
        rules = session.exec(select(AvailabilityRule).where(
            AvailabilityRule.provider_id == provider.id, AvailabilityRule.weekday == day.weekday())).all()
        for rule in rules:
            start_h, start_m = map(int, rule.start_time.split(":"))
            end_h, end_m = map(int, rule.end_time.split(":"))
            cursor = datetime.combine(day, time(start_h, start_m))
            finish = datetime.combine(day, time(end_h, end_m))
            while cursor + timedelta(minutes=service.duration_minutes) <= finish:
                end = cursor + timedelta(minutes=service.duration_minutes)
                conflicts = session.exec(select(Appointment).where(
                    Appointment.provider_id == provider.id,
                    Appointment.status.in_(["pending", "confirmed"]),
                    Appointment.start_at < end, Appointment.end_at > cursor)).all()
                if not conflicts and cursor > datetime.now():
                    slots.append({"provider_id": provider.id, "provider_name": provider.name,
                                  "start_at": cursor.isoformat(), "end_at": end.isoformat()})
                cursor += timedelta(minutes=rule.slot_minutes)
    return sorted(slots, key=lambda x: x["start_at"])

def create_appointment(session: Session, payload, mode="auto"):
    service = session.get(Service, payload.service_id)
    provider = session.get(Provider, payload.provider_id)
    business = session.get(Business, payload.business_id)
    if not business or not business.active:
        raise ValueError("That business is not available.")
    if not service or service.business_id != payload.business_id or not service.active:
        raise ValueError("That service is not available for this business.")
    if not provider or provider.business_id != payload.business_id or not provider.active:
        raise ValueError("That provider is not available for this business.")
    start = payload.start_at.replace(tzinfo=None)
    end = start + timedelta(minutes=service.duration_minutes)
    if start <= datetime.now():
        raise ValueError("Please choose a future appointment time.")
    slots = available_slots(session, payload.business_id, payload.service_id, start.date(), provider.id)
    if not any(datetime.fromisoformat(slot["start_at"]) == start for slot in slots):
        raise ValueError("That exact time is not an available slot. Please choose one of the listed times.")
    conflicts = session.exec(select(Appointment).where(
        Appointment.provider_id == provider.id, Appointment.status.in_(["pending", "confirmed"]),
        Appointment.start_at < end, Appointment.end_at > start)).all()
    if conflicts:
        raise ValueError("That time has just been taken. Please choose another slot.")
    customer = session.exec(select(Customer).where(Customer.phone == payload.customer_phone)).first()
    if not customer:
        customer = Customer(name=payload.customer_name, phone=payload.customer_phone, email=payload.customer_email)
        session.add(customer); session.commit(); session.refresh(customer)
    else:
        customer.name = payload.customer_name
        customer.email = payload.customer_email
        session.add(customer)
    appointment = Appointment(business_id=payload.business_id, service_id=payload.service_id,
        provider_id=provider.id, customer_id=customer.id, start_at=start, end_at=end,
        status="pending" if mode == "approval" else "confirmed", source=payload.source, notes=payload.notes)
    session.add(appointment); session.commit(); session.refresh(appointment)
    return appointment
