from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
import uuid
import os

# ── Mount static FIRST ────────────────────────────────────────────────────────
app = FastAPI(title="FreshPress Laundry System", version="1.0.0")

# ── In-Memory Storage ─────────────────────────────────────────────────────────
orders_db: dict = {}

# ── Price Config ──────────────────────────────────────────────────────────────
PRICE_LIST = {
    "shirt":     49,
    "pants":     59,
    "saree":     99,
    "suit":      149,
    "jacket":    129,
    "bedsheet":  89,
    "curtain":   119,
    "t-shirt":   39,
    "dress":     89,
    "sweater":   79,
}

VALID_STATUSES = ["RECEIVED", "PROCESSING", "READY", "DELIVERED"]

# ── Models ────────────────────────────────────────────────────────────────────
class GarmentItem(BaseModel):
    name: str
    quantity: int

class CreateOrderRequest(BaseModel):
    customer_name: str
    phone: str
    garments: List[GarmentItem]
    estimated_days: Optional[int] = 3

class UpdateStatusRequest(BaseModel):
    status: str

# ── Helpers ───────────────────────────────────────────────────────────────────
def calculate_bill(garments: List[GarmentItem]):
    total = 0.0
    items = []
    for g in garments:
        name = g.name.lower().strip()
        price = PRICE_LIST.get(name, 59)
        subtotal = price * g.quantity
        total += subtotal
        items.append({
            "name": g.name,
            "quantity": g.quantity,
            "price_per_item": price,
            "subtotal": subtotal
        })
    return round(total, 2), items

# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/prices")
def get_prices():
    return {"prices": PRICE_LIST}


@app.post("/orders", status_code=201)
def create_order(req: CreateOrderRequest):
    if not req.garments:
        raise HTTPException(status_code=400, detail="At least one garment required")
    if not req.phone.strip():
        raise HTTPException(status_code=400, detail="Phone number required")

    order_id = "DRY-" + str(uuid.uuid4())[:8].upper()
    total_bill, garment_details = calculate_bill(req.garments)
    now = datetime.now()
    est_delivery = (now + timedelta(days=req.estimated_days or 3)).strftime("%Y-%m-%d")

    orders_db[order_id] = {
        "order_id": order_id,
        "customer_name": req.customer_name.strip(),
        "phone": req.phone.strip(),
        "garments": garment_details,
        "total_bill": total_bill,
        "status": "RECEIVED",
        "created_at": now.isoformat(),
        "estimated_delivery": est_delivery,
        "updated_at": now.isoformat(),
    }

    return {
        "message": "Order created successfully",
        "order_id": order_id,
        "total_bill": total_bill,
        "estimated_delivery": est_delivery,
        "garments": garment_details,
    }


@app.get("/orders")
def list_orders(
    status: Optional[str] = Query(None),
    name: Optional[str] = Query(None),
    phone: Optional[str] = Query(None),
    garment: Optional[str] = Query(None),
):
    results = list(orders_db.values())
    if status:
        results = [o for o in results if o["status"].upper() == status.upper()]
    if name:
        results = [o for o in results if name.lower() in o["customer_name"].lower()]
    if phone:
        results = [o for o in results if phone in o["phone"]]
    if garment:
        results = [o for o in results if any(garment.lower() in g["name"].lower() for g in o["garments"])]
    return {"total": len(results), "orders": results}


@app.get("/orders/{order_id}")
def get_order(order_id: str):
    order = orders_db.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
    return order


@app.patch("/orders/{order_id}/status")
def update_status(order_id: str, req: UpdateStatusRequest):
    order = orders_db.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
    if req.status.upper() not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail=f"Invalid status. Use one of: {VALID_STATUSES}")
    order["status"] = req.status.upper()
    order["updated_at"] = datetime.now().isoformat()
    return {"message": "Status updated", "order_id": order_id, "new_status": order["status"]}


@app.delete("/orders/{order_id}")
def delete_order(order_id: str):
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
    del orders_db[order_id]
    return {"message": f"Order {order_id} deleted"}


@app.get("/dashboard")
def dashboard():
    all_orders = list(orders_db.values())
    total_revenue = sum(o["total_bill"] for o in all_orders)
    status_counts = {s: 0 for s in VALID_STATUSES}
    for o in all_orders:
        status_counts[o["status"]] = status_counts.get(o["status"], 0) + 1
    top_garments: dict = {}
    for o in all_orders:
        for g in o["garments"]:
            key = g["name"].lower()
            top_garments[key] = top_garments.get(key, 0) + g["quantity"]
    top_sorted = sorted(top_garments.items(), key=lambda x: x[1], reverse=True)[:5]
    return {
        "total_orders": len(all_orders),
        "total_revenue": round(total_revenue, 2),
        "orders_per_status": status_counts,
        "top_garments": [{"garment": k, "quantity": v} for k, v in top_sorted],
    }


# ── Serve frontend ────────────────────────────────────────────────────────────
@app.get("/")
def root():
    return FileResponse(os.path.join("static", "index.html"))

app.mount("/static", StaticFiles(directory="static"), name="static")