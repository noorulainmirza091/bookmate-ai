"use client";

import { useMemo, useState } from "react";

const demoServices = [
  { id: 1, name: "Consultation", duration_minutes: 30 },
  { id: 2, name: "Standard Appointment", duration_minutes: 45 },
  { id: 3, name: "Extended Session", duration_minutes: 60 },
];

export default function Home() {
  const [service, setService] = useState("1");
  const [date, setDate] = useState(new Date(Date.now() + 86400000).toISOString().slice(0, 10));
  const [time, setTime] = useState("");
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [status, setStatus] = useState("");

  const slots = useMemo(() => ["09:00", "10:00", "11:30", "13:00", "14:30", "16:00"], [date, service]);

  function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!time) return;
    setStatus("This is the public preview. Your details have not been sent and no appointment has been booked. Connect the live BookMate backend to enable real bookings.");
  }

  return (
    <main>
      <header><b>BookMate <span>AI</span></b><small>Universal appointment booking</small></header>
      <section className="hero">
        <p className="eyebrow">YOUR TIME. BOOKED BEAUTIFULLY.</p>
        <h1>Appointments, made simple.</h1>
        <p>One simple place to discover availability and request an appointment.</p>
      </section>
      <section className="panel">
        <div className="preview-note">LIVE WEBSITE PREVIEW · DEMO MODE</div>
        <h2>Book an appointment</h2>
        <form onSubmit={submit}>
          <label>Service<select value={service} onChange={e => {setService(e.target.value);setTime("");}}>{demoServices.map(s => <option key={s.id} value={s.id}>{s.name} · {s.duration_minutes} min</option>)}</select></label>
          <label>Date<input type="date" min={new Date().toISOString().slice(0,10)} value={date} onChange={e => {setDate(e.target.value);setTime("");}} /></label>
          <label>Available demo times<div className="slots">{slots.map(t => <button type="button" key={t} className={time === t ? "chosen" : ""} onClick={() => setTime(t)}>{t}</button>)}</div></label>
          <label>Your name<input required minLength={2} value={name} onChange={e => setName(e.target.value)} placeholder="Your name" /></label>
          <label>Phone / WhatsApp<input required value={phone} onChange={e => setPhone(e.target.value)} placeholder="+92..." /></label>
          <label>Email (optional)<input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="you@example.com" /></label>
          <button className="submit" disabled={!time}>Preview booking</button>
        </form>
        {status && <p className="status">{status}</p>}
      </section>
      <footer>BookMate AI · Public preview</footer>
    </main>
  );
}
