# BookMate AI — Universal Appointment Booking

A full-stack starter for a multi-business appointment booking platform with:
- Responsive website chat + booking interface
- FastAPI backend
- SQLite for local development; PostgreSQL via `DATABASE_URL` in production
- Business, service, provider, availability, customer and appointment models
- Conflict-safe appointment creation
- OpenAI-powered conversational booking assistant (optional; deterministic fallback included)
- WhatsApp Cloud API webhook and outbound confirmation integration (optional)
- Human handoff / approval workflow
- Docker Compose setup

## 1. Run locally

Requirements: Python 3.11+, Node.js 20+, npm.

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

The backend creates a local SQLite database automatically and seeds a demo business, services and providers on first startup.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open http://localhost:3000.

## 2. Configure AI

Set `OPENAI_API_KEY` and optionally `OPENAI_MODEL` in `backend/.env`.
Without an API key, the assistant uses a simple guided flow and can still create bookings.

## 3. Configure WhatsApp

Create a Meta WhatsApp Business Cloud API app and configure these backend environment variables:

- `WHATSAPP_TOKEN`
- `WHATSAPP_PHONE_NUMBER_ID`
- `WHATSAPP_VERIFY_TOKEN`
- `WHATSAPP_APP_SECRET` (recommended for webhook signature verification)

Set the Meta webhook callback URL to:
`https://YOUR_PUBLIC_API_URL/whatsapp/webhook`

Subscribe the webhook to `messages`. For local development, expose port 8000 with a secure tunnel.

WhatsApp messages can be received through the webhook. The application replies with the same booking assistant and sends booking confirmations when credentials are configured. Meta requires approved templates for certain business-initiated messages outside the customer-service window.

## 4. Human approval mode

Set `BOOKING_MODE=approval` to create requests as `pending` for an administrator to approve.
Set `BOOKING_MODE=auto` to confirm a slot immediately after checking for conflicts.
The demo UI exposes an admin appointments view. In production, protect admin endpoints with authentication and role-based access before public launch.

## 5. Important production work before launch

This is a runnable MVP foundation, not a finished regulated-industry product. Before taking real customer bookings:
- Add authentication (OAuth/passwordless) and business-owner/admin roles.
- Add tenant isolation and authorization to every business-scoped endpoint.
- Use managed PostgreSQL, migrations (Alembic), backups and monitoring.
- Add rate limits, bot protection, audit logs, idempotency keys and webhook replay protection.
- Configure privacy policy, consent, retention and data deletion.
- Add payment provider integration only if needed; never store card details.
- Add provider-specific rules, buffers, holidays, time zones and recurring availability.
- For healthcare/legal/financial services, add industry-specific compliance and never let the AI make professional decisions.
- Verify WhatsApp business approval, templates and opt-in requirements.
- Add calendar sync (Google/Microsoft) using OAuth before treating external calendars as source of truth.

## 6. Main API

- `GET /health`
- `GET /api/public/businesses`
- `GET /api/public/businesses/{business_id}/catalog`
- `GET /api/availability?business_id=...&service_id=...&date=YYYY-MM-DD`
- `POST /api/appointments`
- `GET /api/appointments`
- `PATCH /api/appointments/{appointment_id}/status`
- `POST /api/assistant/chat`
- `GET /whatsapp/webhook`
- `POST /whatsapp/webhook`

All timestamps are ISO-8601. The demo uses the business timezone, default `Asia/Karachi`.

## 7. Deployment

Run `docker compose up --build` from the repository root. The app will be available at http://localhost:3000 and the API at http://localhost:8000/docs. SQLite data is persisted in a Docker volume. Optional settings can be supplied as environment variables or in a local `.env` file (never commit secrets). For a hosted deployment, set `NEXT_PUBLIC_API_URL` to the public backend URL and configure secrets in your hosting provider's secret manager.

## Current MVP limitations

- The website booking form performs real availability checks and creates appointments in the database.
- The chat assistant currently answers booking questions but does not complete a multi-turn booking on its own; use the booking form to confirm a slot.
- The WhatsApp webhook receives messages and sends assistant replies, but a complete multi-turn WhatsApp booking flow is not implemented yet.
- The admin appointment endpoints and overview are demo-only and are not protected by login/roles. Do not expose them publicly until authentication and tenant authorization are added.
- Calendar synchronization, automated reminders, payments, and production multi-business onboarding are not implemented.
