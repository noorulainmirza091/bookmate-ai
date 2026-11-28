from sqlmodel import Session, select
from .models import Business, Service, Provider, AvailabilityRule

def seed_demo(session: Session):
    if session.exec(select(Business)).first():
        return
    business = Business(name="BookMate Demo Studio", category="General services",
                        description="A sample business for testing appointment booking.")
    session.add(business)
    session.commit()
    session.refresh(business)
    services = [
        Service(business_id=business.id, name="Consultation", duration_minutes=30, price=0),
        Service(business_id=business.id, name="Extended session", duration_minutes=60, price=0),
    ]
    providers = [Provider(business_id=business.id, name="Alex Morgan"),
                 Provider(business_id=business.id, name="Sam Taylor")]
    session.add_all(services + providers)
    session.commit()
    for provider in providers:
        session.refresh(provider)
        for weekday in range(5):
            session.add(AvailabilityRule(provider_id=provider.id, weekday=weekday,
                                         start_time="09:00", end_time="17:00", slot_minutes=30))
    session.commit()
