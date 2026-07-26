import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_sqlalchemy import SQLAlchemy
from apscheduler.schedulers.background import BackgroundScheduler
import requests
from groq import Groq
from dotenv import load_dotenv
load_dotenv()

# ---------------------------------------------------------------------------
# CONFIG - put your real values here
# ---------------------------------------------------------------------------
DATA_GOV_API_KEY = os.environ.get("DATA_GOV_API_KEY")
RESOURCE_ID = os.environ.get("RESOURCE_ID")
API_URL = f"https://api.data.gov.in/resource/{RESOURCE_ID}"
api_key = os.getenv("GROQ_API_KEY")

REFRESH_INTERVAL_HOURS = 3   # how often to pull fresh data from data.gov.in
RECORDS_PER_FETCH = 500

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = "FarmSaathi_secret_key_2026"

db_path = os.path.join(app.root_path, "FarmSaathi.db")
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ==========================================
# SQLAlchemy Database Models
# ==========================================

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    full_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(30), nullable=False)  # 'farmer' or 'customer'
    location_name = db.Column(db.String(120), default='Vadodara, Gujarat')

    def to_dict(self):
        return {
            'id': self.id,
            'full_name': self.full_name,
            'phone': self.phone,
            'email': self.email,
            'role': self.role,
            'location_name': self.location_name
        }


class Produce(db.Model):
    __tablename__ = 'produce'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    farmer_id = db.Column(db.Integer, nullable=False)
    farmer_name = db.Column(db.String(120))
    crop_name = db.Column(db.String(120), nullable=False)
    price_per_kg = db.Column(db.Float, nullable=False)
    quantity_kg = db.Column(db.Float, nullable=False)
    available_kg = db.Column(db.Float, nullable=False)
    location_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30))
    description = db.Column(db.Text)
    is_organic = db.Column(db.Integer, default=0)
    photo_url = db.Column(db.Text)
    status = db.Column(db.String(30), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'farmer_id': self.farmer_id,
            'farmer_name': self.farmer_name,
            'crop_name': self.crop_name,
            'price_per_kg': self.price_per_kg,
            'quantity_kg': self.quantity_kg,
            'available_kg': self.available_kg,
            'location_name': self.location_name,
            'phone': self.phone,
            'description': self.description,
            'is_organic': self.is_organic,
            'photo_url': self.photo_url,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }


class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    customer_id = db.Column(db.Integer, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    delivery_fee = db.Column(db.Float, default=0)
    delivery_type = db.Column(db.String(30), default='delivery')
    delivery_address = db.Column(db.Text)
    status = db.Column(db.String(30), default='pending')
    pickup_otp = db.Column(db.String(10))
    payment_method = db.Column(db.String(30), default='upi')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, include_items=True):
        res = {
            'id': self.id,
            'customer_id': self.customer_id,
            'total_amount': self.total_amount,
            'delivery_fee': self.delivery_fee,
            'delivery_type': self.delivery_type,
            'delivery_address': self.delivery_address,
            'status': self.status,
            'pickup_otp': self.pickup_otp,
            'payment_method': self.payment_method,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }
        if include_items:
            items = OrderItem.query.filter_by(order_id=self.id).all()
            res['order_items'] = [i.to_dict() for i in items]
        return res


class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_id = db.Column(db.Integer, nullable=False)
    produce_id = db.Column(db.Integer)
    crop_name = db.Column(db.String(120), nullable=False)
    quantity_kg = db.Column(db.Float, nullable=False)
    price_per_kg = db.Column(db.Float, nullable=False)
    subtotal = db.Column(db.Float, nullable=False)
    farmer_id = db.Column(db.Integer)

    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'produce_id': self.produce_id,
            'crop_name': self.crop_name,
            'quantity_kg': self.quantity_kg,
            'price_per_kg': self.price_per_kg,
            'subtotal': self.subtotal,
            'farmer_id': self.farmer_id
        }


class CartItem(db.Model):
    __tablename__ = 'cart'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, nullable=False)
    produce_id = db.Column(db.Integer, nullable=False)
    quantity_kg = db.Column(db.Float, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'produce_id': self.produce_id,
            'quantity_kg': self.quantity_kg
        }


class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, nullable=False)
    type = db.Column(db.String(50), default='general')
    title = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'type': self.type,
            'title': self.title,
            'body': self.body,
            'is_read': self.is_read,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }


class MandiPrice(db.Model):
    __tablename__ = 'mandi_price'
    id = db.Column(db.Integer, primary_key=True)
    commodity = db.Column(db.String(100), index=True)
    market = db.Column(db.String(150))        # mandi name
    district = db.Column(db.String(100))
    state = db.Column(db.String(100))
    min_price = db.Column(db.Float)
    max_price = db.Column(db.Float)
    modal_price = db.Column(db.Float)
    grade = db.Column(db.String(50))
    arrival_date = db.Column(db.String(20))    # keep as string e.g. "24/07/2026"
    fetched_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "commodity": self.commodity,
            "market": self.market,
            "district": self.district,
            "state": self.state,
            "min_price": self.min_price,
            "max_price": self.max_price,
            "modal_price": self.modal_price,
            # data.gov.in gives prices per quintal (100kg) - convert to per-kg too
            "min_price_per_kg": round((self.min_price or 0) / 100, 2),
            "max_price_per_kg": round((self.max_price or 0) / 100, 2),
            "modal_price_per_kg": round((self.modal_price or 0) / 100, 2),
            "grade": self.grade,
            "date": self.arrival_date,
        }


# ---------------------------------------------------------------------------
# FETCH LOGIC - pulls from data.gov.in and upserts into local DB
# ---------------------------------------------------------------------------
def fetch_mandi_prices(state=None, commodity=None):
    """Fetch fresh records from data.gov.in and store them locally."""
    params = {
        "api-key": DATA_GOV_API_KEY,
        "format": "json",
        "limit": RECORDS_PER_FETCH,
    }
    if state:
        params["filters[state]"] = state
    if commodity:
        params["filters[commodity]"] = commodity

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
        "Accept": "application/json",
    }

    data = None
    max_attempts = 3
    for attempt in range(1, max_attempts + 1):
        try:
            print(f"[fetch_mandi_prices] Attempt {attempt}/{max_attempts}: calling {API_URL}")
            resp = requests.get(API_URL, params=params, headers=headers, timeout=45)
            resp.raise_for_status()
            data = resp.json()
            break
        except requests.exceptions.Timeout:
            print(f"[fetch_mandi_prices] Attempt {attempt} timed out after 45s.")
        except requests.RequestException as e:
            print(f"[fetch_mandi_prices] API error on attempt {attempt}: {e}")
            break  # non-timeout errors (like 403/404) won't fix themselves on retry

    if data is None:
        print("[fetch_mandi_prices] All attempts failed - no data fetched this cycle.")
        return

    records = data.get("records", [])
    if not records:
        print("[fetch_mandi_prices] No records returned.")
        return

    with app.app_context():
        for r in records:
            try:
                entry = MandiPrice(
                    commodity=r.get("commodity"),
                    market=r.get("market"),
                    district=r.get("district"),
                    state=r.get("state"),
                    min_price=float(r.get("min_price") or 0),
                    max_price=float(r.get("max_price") or 0),
                    modal_price=float(r.get("modal_price") or 0),
                    grade=r.get("grade", "FAQ"),
                    arrival_date=r.get("arrival_date"),
                )
                db.session.add(entry)
            except (TypeError, ValueError):
                continue  # skip malformed rows
        db.session.commit()
        print(f"[fetch_mandi_prices] Inserted {len(records)} records at {datetime.utcnow()}")


# ---------------------------------------------------------------------------
# SCHEDULER - auto refresh every REFRESH_INTERVAL_HOURS
# ---------------------------------------------------------------------------
def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(fetch_mandi_prices, "interval", hours=REFRESH_INTERVAL_HOURS,
                       next_run_time=datetime.now())  # also run once immediately on startup
    scheduler.start()


# ==========================================
# Frontend Page Routes
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email, password=password).first()
        if user:
            session["user_id"] = user.id
            session["user_name"] = user.full_name
            session["user_role"] = user.role
            return redirect(url_for("dashboard"))
        else:
            return render_template("login.html", error="Invalid email or password.")
    return render_template("login.html")


@app.route("/signup", methods=["GET", "POST"])
def signup_page():
    if request.method == "POST":
        role = request.form.get("role", "farmer")
        full_name = request.form.get("fullName", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        existing = User.query.filter_by(email=email).first()
        if existing:
            return render_template("signup.html", error="An account with this email already exists.")

        user = User(full_name=full_name, phone=phone, email=email, password=password, role=role)
        db.session.add(user)
        db.session.commit()

        session["user_id"] = user.id
        session["user_name"] = user.full_name
        session["user_role"] = user.role
        return redirect(url_for("dashboard"))

    return render_template("signup.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/profile")
def profile_page():
    return render_template("profile.html")


@app.route("/marketplace")
def marketplace():
    return render_template("marketplace.html")


@app.route("/mandi-rates")
def mandi_rates():
    return render_template("prices.html")


@app.route("/cart")
def cart():
    return render_template("cart.html")


@app.route("/checkout")
def checkout():
    return render_template("checkout.html")


@app.route("/orders")
def orders():
    return render_template("orders.html")


@app.route("/farmer/orders")
def farmer_orders():
    return render_template("farmer-orders.html")


@app.route("/sell-produce", methods=["GET", "POST"])
def sell_produce():
    if request.method == "POST":
        user_id = session.get("user_id", 1)
        user = User.query.get(user_id)
        user_name = user.full_name if user else session.get("user_name", "Farmer")

        crop_name = request.form.get("cropName")
        price = float(request.form.get("price", 0))
        quantity = float(request.form.get("quantity", 0))
        phone = request.form.get("phone", "")
        location = request.form.get("location", "")
        photo_url = request.form.get("photoUrl", "")
        description = request.form.get("description", "")
        is_organic = 1 if request.form.get("isOrganic") else 0

        p = Produce(
            farmer_id=user_id, farmer_name=user_name, crop_name=crop_name,
            price_per_kg=price, quantity_kg=quantity, available_kg=quantity,
            location_name=location, phone=phone, description=description,
            is_organic=is_organic, photo_url=photo_url
        )
        db.session.add(p)
        db.session.commit()
        flash("Listing posted successfully!")
        return redirect(url_for("sell_produce"))

    return render_template("sell-produce.html")


# Placeholder UI routes for AI / Advanced features
@app.route("/crop-doctor")
def crop_doctor():
    return render_template("coming-soon.html", page_title="AI Crop Doctor")


@app.route("/mandi-map")
def mandi_map():
    return render_template("coming-soon.html", page_title="AI Mandi Map & Price Predictor")

API_KEY = os.environ.get("weather_API_KEY")   
@app.route("/weather", methods=["GET","POST"])
def weather():

    weather_data = None

    if request.method == "POST":

        city = request.form.get("city")


        url = f"http://api.weatherapi.com/v1/forecast.json?key={API_KEY}&q={city}&days=1&aqi=no&alerts=no"


        response = requests.get(url)


        if response.status_code == 200:
            weather_data = response.json()


    return render_template(
        "weather.html",
        weather=weather_data
    )

@app.route("/notifications")
def notifications():
    return render_template("coming-soon.html", page_title="Smart Notifications")


@app.route("/storage-advisor")
def storage_advisor():
    return render_template("coming-soon.html", page_title="AI Storage Advisor")


@app.route("/community")
def community():
    return render_template("coming-soon.html", page_title="Community Forum & AI Chatbot")


@app.route("/schemes")
def schemes():
    return render_template("schemes.html")


@app.route("/about")
def about_page():
    return render_template("about.html")


@app.route("/faq")
def faq_page():
    return render_template("faq.html")


@app.route("/blog")
def blog_page():
    return render_template("blog.html")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing. Check your .env file.")

client = Groq(api_key=api_key)

# ... aapke baaki routes ...
if not api_key:
    raise ValueError("GROQ_API_KEY is missing. Check your .env file.")

client = Groq(api_key=api_key)

@app.route("/aichat")
def farmer_ai_chat():
    return render_template("aichat.html")

@app.route("/chat", methods=["POST"])
def chat():

    try:
        data = request.get_json()

        user_message = data.get("message", "").strip()
        language = data.get("language", "English")

        if not user_message:
            return jsonify({
                "reply": "Please enter a question."
            })

        system_prompt = f"""
You are a helpful AI assistant for Indian farmers.

The farmer selected this language:
{language}

IMPORTANT:
Always answer the farmer in {language}.

Use very simple words that farmers can easily understand.

You can help with:
- Farming
- Crops
- Crop diseases
- Pests
- Fertilizers
- Irrigation
- Seeds
- Government schemes
- Mandi information
- General agriculture questions

If the farmer asks about a crop problem,
ask for the crop name and symptoms if needed.

Do not invent government schemes,
prices, deadlines, or official links.

If you are unsure, clearly say that you are unsure.
"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            temperature=0.3,
            max_tokens=500
        )

        answer = response.choices[0].message.content

        return jsonify({
            "reply": answer
        })

    except Exception as e:

        print("ERROR:", e)

        return jsonify({
            "reply": "Error: " + str(e)
        }), 500


# ==========================================
# REST API Endpoints for Full CRUD Operations
# ==========================================

# --- Auth & Profile APIs ---
@app.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json() or {}
    email = data.get("email", "").strip()
    password = data.get("password", "")
    user = User.query.filter_by(email=email, password=password).first()
    if user:
        session["user_id"] = user.id
        session["user_name"] = user.full_name
        session["user_role"] = user.role
        return jsonify({"user": user.to_dict()})
    return jsonify({"error": "Invalid email or password"}), 400


@app.route("/api/auth/signup", methods=["POST"])
def api_signup():
    data = request.get_json() or {}
    full_name = data.get("fullName", "").strip()
    phone = data.get("phone", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "")
    role = data.get("role", "farmer")

    existing = User.query.filter_by(email=email).first()
    if existing:
        return jsonify({"error": "Email already registered"}), 400

    user = User(full_name=full_name, phone=phone, email=email, password=password, role=role)
    db.session.add(user)
    db.session.commit()

    session["user_id"] = user.id
    session["user_name"] = user.full_name
    session["user_role"] = user.role
    return jsonify({"user": user.to_dict()})


@app.route("/api/auth/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"success": True})


@app.route("/api/user/profile", methods=["GET", "POST"])
def api_user_profile():
    user_id = session.get("user_id")
    if not user_id:
        # Fallback to query param or default user 1 for demo
        user_id = request.args.get("user_id", 1, type=int)

    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    if request.method == "POST":
        data = request.get_json() or {}
        if "full_name" in data and data["full_name"]:
            user.full_name = data["full_name"].strip()
        if "phone" in data and data["phone"]:
            user.phone = data["phone"].strip()
        if "location_name" in data and data["location_name"]:
            user.location_name = data["location_name"].strip()
        if "password" in data and data["password"]:
            user.password = data["password"].strip()

        db.session.commit()
        session["user_name"] = user.full_name
        return jsonify({"success": True, "user": user.to_dict()})

    return jsonify({"user": user.to_dict()})


# --- Produce / Listings CRUD APIs ---
@app.route("/api/produce", methods=["GET"])
def get_produce():
    farmer_id = request.args.get("farmer_id")
    if farmer_id:
        rows = Produce.query.filter_by(farmer_id=int(farmer_id)).order_by(Produce.id.desc()).all()
    else:
        rows = Produce.query.filter_by(status='active').order_by(Produce.id.desc()).all()
    return jsonify([r.to_dict() for r in rows])


@app.route("/api/produce/<int:id>", methods=["GET"])
def get_single_produce(id):
    p = Produce.query.get(id)
    if p:
        return jsonify(p.to_dict())
    return jsonify({"error": "Produce not found"}), 404


@app.route("/api/produce", methods=["POST"])
def create_produce():
    data = request.get_json() or {}
    farmer_id = data.get("farmer_id", session.get("user_id", 1))
    farmer_name = data.get("farmer_name", session.get("user_name", "Farmer"))
    crop_name = data.get("crop_name")
    price_per_kg = float(data.get("price_per_kg", 0))
    quantity_kg = float(data.get("quantity_kg", 0))
    available_kg = float(data.get("available_kg", quantity_kg))
    location_name = data.get("location_name", "Vadodara, Gujarat")
    phone = data.get("phone", "")
    description = data.get("description", "")
    is_organic = 1 if data.get("is_organic") else 0
    photo_url = data.get("photo_url", "")

    p = Produce(
        farmer_id=farmer_id, farmer_name=farmer_name, crop_name=crop_name,
        price_per_kg=price_per_kg, quantity_kg=quantity_kg, available_kg=available_kg,
        location_name=location_name, phone=phone, description=description,
        is_organic=is_organic, photo_url=photo_url
    )
    db.session.add(p)
    db.session.commit()
    return jsonify({"success": True, "id": p.id, "produce": p.to_dict()})


@app.route("/api/produce/<int:id>/update", methods=["POST", "PUT"])
def update_produce(id):
    p = Produce.query.get(id)
    if not p:
        return jsonify({"error": "Listing not found"}), 404

    data = request.get_json() or {}
    if "crop_name" in data:
        p.crop_name = data["crop_name"]
    if "price_per_kg" in data and data["price_per_kg"] is not None:
        p.price_per_kg = float(data["price_per_kg"])
    if "available_kg" in data and data["available_kg"] is not None:
        p.available_kg = float(data["available_kg"])
    if "quantity_kg" in data and data["quantity_kg"] is not None:
        p.quantity_kg = float(data["quantity_kg"])
    if "location_name" in data:
        p.location_name = data["location_name"]
    if "phone" in data:
        p.phone = data["phone"]
    if "description" in data:
        p.description = data["description"]
    if "is_organic" in data:
        p.is_organic = 1 if data["is_organic"] else 0
    if "photo_url" in data:
        p.photo_url = data["photo_url"]
    if "status" in data:
        p.status = data["status"]

    db.session.commit()
    return jsonify({"success": True, "produce": p.to_dict()})


@app.route("/api/produce/<int:id>/delete", methods=["POST", "DELETE"])
def delete_produce(id):
    p = Produce.query.get(id)
    if p:
        db.session.delete(p)
        db.session.commit()
        return jsonify({"success": True})
    return jsonify({"error": "Listing not found"}), 404


# --- Orders CRUD APIs ---
@app.route("/api/orders", methods=["GET"])
def get_orders():
    customer_id = request.args.get("customer_id")
    if customer_id:
        orders_list = Order.query.filter_by(customer_id=int(customer_id)).order_by(Order.id.desc()).all()
    else:
        orders_list = Order.query.order_by(Order.id.desc()).all()

    return jsonify([o.to_dict(include_items=True) for o in orders_list])


@app.route("/api/farmer/orders", methods=["GET"])
def get_farmer_orders_api():
    farmer_id = request.args.get("farmer_id", session.get("user_id"))
    if not farmer_id:
        return jsonify([])

    items = OrderItem.query.filter_by(farmer_id=int(farmer_id)).all()
    order_ids = list(set([i.order_id for i in items]))

    orders_list = Order.query.filter(Order.id.in_(order_ids)).order_by(Order.id.desc()).all()
    result = []
    for o in orders_list:
        o_dict = o.to_dict(include_items=False)
        o_dict['order_items'] = [i.to_dict() for i in items if i.order_id == o.id]
        cust = User.query.get(o.customer_id)
        if cust:
            o_dict['customer_name'] = cust.full_name
            o_dict['customer_phone'] = cust.phone
        result.append(o_dict)

    return jsonify(result)


@app.route("/api/orders/create", methods=["POST"])
def create_order():
    data = request.get_json() or {}
    order_data = data.get("order", {})
    items_data = data.get("items", [])

    customer_id = order_data.get("customer_id", session.get("user_id", 1))
    total_amount = float(order_data.get("total_amount", 0))
    delivery_fee = float(order_data.get("delivery_fee", 0))
    delivery_type = order_data.get("delivery_type", "delivery")
    delivery_address = order_data.get("delivery_address", "")
    status = order_data.get("status", "pending")
    pickup_otp = order_data.get("pickup_otp", None)

    order = Order(
        customer_id=customer_id, total_amount=total_amount, delivery_fee=delivery_fee,
        delivery_type=delivery_type, delivery_address=delivery_address,
        status=status, pickup_otp=pickup_otp
    )
    db.session.add(order)
    db.session.commit()

    for item in items_data:
        oi = OrderItem(
            order_id=order.id, produce_id=item.get("listing_id"),
            crop_name=item.get("crop_name"), quantity_kg=float(item.get("quantity_kg", 1)),
            price_per_kg=float(item.get("price_per_kg", 0)),
            subtotal=float(item.get("subtotal", 0)),
            farmer_id=item.get("farmer_id")
        )
        db.session.add(oi)

        # Deduct available_kg from produce table
        p_id = item.get("listing_id")
        if p_id:
            p = Produce.query.get(p_id)
            if p:
                p.available_kg = max(0.0, p.available_kg - float(item.get("quantity_kg", 1)))

    db.session.commit()
    return jsonify({"success": True, "order_id": order.id})


@app.route("/api/orders/<int:order_id>/status", methods=["POST"])
def update_order_status(order_id):
    order = Order.query.get(order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404

    data = request.get_json() or {}
    new_status = data.get("status", "completed")
    order.status = new_status
    db.session.commit()

    # Create notification for customer
    notif = Notification(
        user_id=order.customer_id,
        type="order_status",
        title=f"Order #{order.id} Status Updated",
        body=f"Your order status is now: {new_status.replace('_', ' ').title()}."
    )
    db.session.add(notif)
    db.session.commit()

    return jsonify({"success": True})


# --- Cart CRUD APIs ---
@app.route("/api/cart", methods=["GET"])
def get_cart_api():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify([])
    items = CartItem.query.filter_by(user_id=user_id).all()
    return jsonify([i.to_dict() for i in items])


@app.route("/api/cart/sync", methods=["POST"])
def sync_cart():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"success": True, "synced": False})

    data = request.get_json() or {}
    items = data.get("items", [])

    CartItem.query.filter_by(user_id=user_id).delete()
    for i in items:
        p_id = i.get("listing_id") or i.get("produce_id")
        q_kg = float(i.get("quantity_kg", 1))
        if p_id:
            ci = CartItem(user_id=user_id, produce_id=p_id, quantity_kg=q_kg)
            db.session.add(ci)

    db.session.commit()
    return jsonify({"success": True, "synced": True})


@app.route("/api/cart/clear", methods=["POST"])
def clear_cart_api():
    user_id = session.get("user_id")
    if user_id:
        CartItem.query.filter_by(user_id=user_id).delete()
        db.session.commit()
    return jsonify({"success": True})


# --- Mandi Rates APIs (matched to the real MandiPrice model fields) ---
@app.route("/api/prices")
def api_prices():
    """Paginated table data for DataTables.js (server-side processing)."""
    draw = request.args.get("draw", 1, type=int)
    start = request.args.get("start", 0, type=int)
    length = request.args.get("length", 25, type=int)
    search_value = request.args.get("search[value]", "", type=str)

    query = MandiPrice.query
    if search_value:
        like = f"%{search_value}%"
        query = query.filter(
            db.or_(
                MandiPrice.commodity.ilike(like),
                MandiPrice.market.ilike(like),
                MandiPrice.state.ilike(like),
                MandiPrice.district.ilike(like),
            )
        )

    total_records = MandiPrice.query.count()
    filtered_records = query.count()

    rows = (
        query.order_by(MandiPrice.fetched_at.desc())
        .offset(start)
        .limit(length)
        .all()
    )

    return jsonify({
        "draw": draw,
        "recordsTotal": total_records,
        "recordsFiltered": filtered_records,
        "data": [r.to_dict() for r in rows],
    })


@app.route("/api/price-trend")
def api_price_trend():
    """Line-chart data: modal price over time for one commodity (optionally one mandi)."""
    commodity = request.args.get("commodity")
    market = request.args.get("market")

    query = MandiPrice.query.filter(MandiPrice.commodity == commodity)
    if market:
        query = query.filter(MandiPrice.market == market)

    rows = query.order_by(MandiPrice.arrival_date.asc()).all()
    return jsonify({
        "dates": [r.arrival_date for r in rows],
        "modal_prices": [r.modal_price for r in rows],
        "min_prices": [r.min_price for r in rows],
        "max_prices": [r.max_price for r in rows],
        "modal_prices_per_kg": [round((r.modal_price or 0) / 100, 2) for r in rows],
        "min_prices_per_kg": [round((r.min_price or 0) / 100, 2) for r in rows],
        "max_prices_per_kg": [round((r.max_price or 0) / 100, 2) for r in rows],
    })


@app.route("/api/mandi-comparison")
def api_mandi_comparison():
    """Bar-chart data: compare modal price for one commodity across mandis (today's data)."""
    commodity = request.args.get("commodity")
    rows = (
        MandiPrice.query.filter(MandiPrice.commodity == commodity)
        .order_by(MandiPrice.modal_price.desc())
        .limit(10)
        .all()
    )
    return jsonify({
        "mandis": [r.market for r in rows],
        "modal_prices": [r.modal_price for r in rows],
        "modal_prices_per_kg": [round((r.modal_price or 0) / 100, 2) for r in rows],
    })


@app.route("/api/commodities")
def api_commodities():
    """List of distinct commodities, to populate the dropdown filter."""
    rows = db.session.query(MandiPrice.commodity).distinct().all()
    return jsonify(sorted({r[0] for r in rows if r[0]}))


@app.route("/api/mandi-rates", methods=["GET"])
def get_mandi_rates():
    # FIX: was ordering by MandiPrice.price_date, a column that doesn't exist.
    # The real column is arrival_date (and fetched_at for insertion order).
    limit = request.args.get("limit", 500, type=int)
    rows = MandiPrice.query.order_by(MandiPrice.fetched_at.desc()).limit(limit).all()
    return jsonify([r.to_dict() for r in rows])


@app.route("/api/mandi-rates/create", methods=["POST"])
def create_mandi_rate():
    # FIX: was using crop_name / market_name / price_date - none of these
    # exist on MandiPrice. Renamed to match the real model fields:
    # commodity / market / arrival_date.
    data = request.get_json() or {}
    commodity = data.get("commodity") or data.get("crop_name")
    market = data.get("market") or data.get("market_name", "Vadodara Mandi")
    district = data.get("district", "Vadodara")
    state = data.get("state", "Gujarat")
    min_price = float(data.get("min_price", 0))
    max_price = float(data.get("max_price", 0))
    modal_price = float(data.get("modal_price", 0))
    grade = data.get("grade", "FAQ")
    arrival_date = datetime.now().strftime("%d/%m/%Y")

    mp = MandiPrice(
        commodity=commodity, market=market, district=district, state=state,
        min_price=min_price, max_price=max_price, modal_price=modal_price,
        grade=grade, arrival_date=arrival_date
    )
    db.session.add(mp)
    db.session.commit()
    return jsonify({"success": True, "id": mp.id})


@app.route("/api/mandi-rates/<int:id>/delete", methods=["POST", "DELETE"])
def delete_mandi_rate(id):
    mp = MandiPrice.query.get(id)
    if mp:
        db.session.delete(mp)
        db.session.commit()
        return jsonify({"success": True})
    return jsonify({"error": "Mandi price record not found"}), 404


# --- Markets & Notifications APIs ---
@app.route("/api/markets", methods=["GET"])
def get_markets():
    markets = [
        {"id": "m1", "name": "Vadodara Mandi", "district": "Vadodara"},
        {"id": "m2", "name": "Anand APMC", "district": "Anand"},
        {"id": "m3", "name": "Rajkot Market Yard", "district": "Rajkot"},
        {"id": "m4", "name": "Ahmedabad APMC", "district": "Ahmedabad"},
        {"id": "m5", "name": "Surat Grain Market", "district": "Surat"}
    ]
    return jsonify(markets)


@app.route("/api/notifications", methods=["GET"])
def get_notifications():
    user_id = request.args.get("user_id", session.get("user_id", 1))
    rows = Notification.query.filter_by(user_id=int(user_id)).order_by(Notification.id.desc()).limit(10).all()
    return jsonify([r.to_dict() for r in rows])


@app.route("/api/notifications", methods=["POST"])
def create_notification():
    data = request.get_json() or {}
    user_id = data.get("user_id", session.get("user_id", 1))
    ntype = data.get("type", "general")
    title = data.get("title", "Notification")
    body = data.get("body", "")

    n = Notification(user_id=user_id, type=ntype, title=title, body=body)
    db.session.add(n)
    db.session.commit()
    return jsonify({"success": True})


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    start_scheduler()
    app.run(debug=True, port=5000)