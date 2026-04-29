# 🧺 LaundryOS — Mini Laundry Order Management System

A lightweight, AI-assisted order management system for dry cleaning stores. Built with FastAPI + vanilla HTML/CSS/JS. No unnecessary abstractions — just a working system.

---

## 🚀 Setup Instructions

### Prerequisites
- Python 3.8+
- pip

### Run Locally

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/laundry-os
cd laundry-os

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the server
uvicorn main:app --reload --port 8000

# 4. Open browser
# http://localhost:8000        → UI
# http://localhost:8000/docs   → Swagger API docs
```

---

## ✅ Features Implemented

### Core
- **Create Order** — Customer name, phone, garments, quantity → auto-calculates bill + unique Order ID (e.g. `DRY-A1B2C3D4`)
- **Order Status Management** — RECEIVED → PROCESSING → READY → DELIVERED, update via UI or API
- **View & Filter Orders** — Filter by status, customer name, phone number, garment type
- **Dashboard** — Total orders, total revenue, orders per status, top garments by volume

### Bonus
- ✅ Simple frontend (HTML/CSS/JS — no framework needed)
- ✅ Estimated delivery date (1/3/5/7 day options)
- ✅ Search by garment type
- ✅ Delete orders
- ✅ Live bill preview while adding garments
- ✅ Full Swagger API docs at `/docs`

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Frontend UI |
| `POST` | `/orders` | Create new order |
| `GET` | `/orders` | List all orders (supports filters) |
| `GET` | `/orders/{id}` | Get specific order |
| `PATCH` | `/orders/{id}/status` | Update order status |
| `DELETE` | `/orders/{id}` | Delete order |
| `GET` | `/dashboard` | Summary stats |
| `GET` | `/prices` | Garment price list |

### Example: Create Order
```bash
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "Rahul Sharma",
    "phone": "9876543210",
    "garments": [
      {"name": "shirt", "quantity": 3},
      {"name": "saree", "quantity": 2}
    ],
    "estimated_days": 3
  }'
```

Response:
```json
{
  "order_id": "DRY-A1B2C3D4",
  "total_bill": 345.0,
  "estimated_delivery": "2025-01-20",
  "garments": [
    {"name": "shirt", "quantity": 3, "price_per_item": 49, "subtotal": 147},
    {"name": "saree", "quantity": 2, "price_per_item": 99, "subtotal": 198}
  ]
}
```

### Example: Update Status
```bash
curl -X PATCH http://localhost:8000/orders/DRY-A1B2C3D4/status \
  -H "Content-Type: application/json" \
  -d '{"status": "PROCESSING"}'
```

### Example: Filter Orders
```bash
# By status
curl "http://localhost:8000/orders?status=READY"

# By name
curl "http://localhost:8000/orders?name=Rahul"

# By garment
curl "http://localhost:8000/orders?garment=saree"
```

---

## 🤖 AI Usage Report

### Tools Used
- **Claude (Anthropic)** — Primary development assistant

---

### Sample Prompts I Used

**Prompt 1 — Project scaffolding:**
> "Build a FastAPI backend for a laundry order management system. Needs: create order with garments + auto billing, status management (RECEIVED/PROCESSING/READY/DELIVERED), filter orders by status/name/phone/garment, dashboard stats. Use in-memory dict storage. Keep it simple."

**Prompt 2 — Frontend:**
> "Build a single-file HTML/CSS/JS frontend for this API. Dark theme, three tabs: Create Order, Orders List, Dashboard. No React, no bundler. Show garment price reference alongside the form."

**Prompt 3 — Bill calculation logic:**
> "Add a live bill preview that updates as the user adds garments, using the /prices endpoint. Show estimated total before submitting."

---

### What AI Got Right
- FastAPI route structure and Pydantic models — clean first pass
- In-memory storage pattern with dict — exactly right for this scope
- UUID-based order ID generation
- Filter query params pattern in FastAPI
- Overall project structure and separation of concerns

### What AI Got Wrong / What I Fixed
1. **Static files mounting** — AI initially mounted static files before defining routes, causing the `/` route to be shadowed. Fixed by moving `app.mount()` to the end of `main.py`.
2. **Bill preview timing** — AI's initial JS called `/prices` inside `addGarmentRow()` on every row add (N API calls). Fixed to call once on init and cache in `prices` variable.
3. **Select vs text input for garments** — AI generated a plain text input. I changed it to a `<select>` dropdown populated from the `/prices` endpoint so users don't mistype garment names.
4. **Missing default price** — AI didn't handle unknown garment types. Added fallback to ₹59 for unlisted items.
5. **CORS** — Not needed for same-origin serving but AI added it unnecessarily. Removed to keep it clean.

---

## ⚖️ Tradeoffs

### What I Skipped
- **Database persistence** — Using in-memory dict. Data resets on server restart. Fine for a demo/MVP.
- **Authentication** — No login system. Not needed for a single-store internal tool at this stage.
- **Input validation** — Phone format, name length etc. not strictly validated beyond "not empty".
- **Pagination** — Orders list returns all results. Would add for 1000+ orders.

### What I'd Improve With More Time
1. **MongoDB integration** — Swap dict for MongoDB Atlas. 2-hour change, persistent data.
2. **WhatsApp notifications** — Notify customer when status changes to READY via Twilio.
3. **Authentication** — Simple JWT auth for store owner login.
4. **Print receipt** — Generate PDF receipt on order creation.
5. **Analytics** — Revenue by day/week charts using Chart.js.
6. **Deploy** — Railway.app deployment (free tier, 15-minute setup).

---

## 💰 Price Configuration

Edit `PRICE_LIST` in `main.py` to customize prices:

```python
PRICE_LIST = {
    "shirt":    49,
    "pants":    59,
    "saree":    99,
    "suit":     149,
    "jacket":   129,
    # add more...
}
```

---

## 🗂 Project Structure

```
laundry-os/
├── main.py           # FastAPI app — all routes and logic
├── requirements.txt  # Dependencies
├── static/
│   └── index.html    # Single-file frontend
└── README.md
```

---

Built by Kinshu Keshri | IIIT Raichur