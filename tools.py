
import psycopg
import logging
from datetime import datetime
from zoneinfo import ZoneInfo
from functools import wraps
from database import get_connection

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)


def success(message, **data):
    return {"success": True, "message": message, **data}


def error(message):
    return {"success": False, "message": message}


def log_tool(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"TOOL CALL: {func.__name__}", flush=True)
        print(f"INPUT: {args} {kwargs}", flush=True)

        try:
            result = func(*args, **kwargs)

        except (psycopg.Error, ValueError, TypeError):
            result = error("Unable to complete the operation.")

        print(f"RESULT: {result}", flush=True)
        return result

    return wrapper


def query(sql, params=()):
    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]


def execute(sql, params=()):
    with get_connection() as conn:
        cursor = conn.execute(sql, params)

        if cursor.description is not None:
            row = cursor.fetchone()
            if row:
                return next(iter(row.values()))

        return None


# =====================================
# CUSTOMER TOOLS
# =====================================

@log_tool
def search_customer(phone: str = "", email: str = ""):

    if not phone and not email:
        return error("Phone or email is required.")

    customers = query(
        """SELECT * FROM customers
        WHERE phone=%s OR LOWER(email)=LOWER(%s)""",
        (phone, email)
    )

    if len(customers) != 1:
        return error("Customer not found or information mismatch.")

    return success("Customer found.", customer=customers[0])


@log_tool
def create_customer(name: str, phone: str, email: str):

    if not all([name.strip(), phone.strip(), email.strip()]):
        return error("All customer fields are required.")

    existing = query(
        """SELECT customer_id FROM customers
        WHERE phone=%s OR LOWER(email)=LOWER(%s)""",
        (phone, email)
    )

    if existing:
        return error("Customer already exists.")

    customer_id = execute(
        """INSERT INTO customers (name, phone, email)
        VALUES (%s, %s, %s)
        RETURNING customer_id""",
        (name, phone, email)
    )

    return success("Customer created.", customer_id=customer_id)


@log_tool
def update_customer(
    customer_id: int,
    name: str = "",
    phone: str = "",
    email: str = ""
):

    customers = query(
        "SELECT * FROM customers WHERE customer_id=%s",
        (customer_id,)
    )

    if not customers:
        return error("Customer not found.")

    old = customers[0]

    execute(
        """UPDATE customers
        SET name=%s, phone=%s, email=%s
        WHERE customer_id=%s""",
        (
            name or old["name"],
            phone or old["phone"],
            email or old["email"],
            customer_id
        )
    )

    return success("Customer information updated.")


# =====================================
# APPOINTMENT TOOLS
# =====================================

def current_time():
    return datetime.now(
        ZoneInfo("Asia/Amman")
    ).replace(tzinfo=None)


def normalize_datetime(value):
    dt = datetime.fromisoformat(value)

    if dt.tzinfo is not None:
        dt = dt.astimezone(
            ZoneInfo("Asia/Amman")
        ).replace(tzinfo=None)

    return dt


@log_tool
def get_available_slots(service_id: int, date: str):

    datetime.strptime(date, "%Y-%m-%d")

    now = current_time().strftime("%Y-%m-%dT%H:%M")

    slots = query(
        """SELECT date, time FROM slots
        WHERE service_id=%s AND date=%s
        AND is_available=1
        AND (date || 'T' || time)>%s
        ORDER BY time""",
        (service_id, date, now)
    )

    if not slots:

        alternatives = query(
            """SELECT date, time FROM slots
            WHERE service_id=%s
            AND is_available=1
            AND (date || 'T' || time)>%s
            ORDER BY ABS(
                CAST(date AS DATE) - CAST(%s AS DATE)
            ), date, time
            LIMIT 5""",
            (service_id, now, date)
        )

        return {
            "success": False,
            "message": "No available appointments.",
            "alternatives": alternatives
        }

    return success(
        "Available appointments found.",
        slots=slots
    )


@log_tool
def book_appointment(
    customer_id: int,
    service_id: int,
    datetime_value: str
):

    dt = normalize_datetime(datetime_value)

    if dt <= current_time():
        return error("Appointment must be in the future.")

    normalized = dt.strftime("%Y-%m-%dT%H:%M")

    with get_connection() as conn:

        cursor = conn.execute(
            """UPDATE slots SET is_available=0
            WHERE service_id=%s AND date=%s
            AND time=%s AND is_available=1""",
            (
                service_id,
                dt.strftime("%Y-%m-%d"),
                dt.strftime("%H:%M")
            )
        )

        if cursor.rowcount == 0:
            return error("Appointment is unavailable.")

        cursor = conn.execute(
            """INSERT INTO appointments
            (customer_id, service_id, datetime, status)
            VALUES (%s, %s, %s, 'Confirmed')
            RETURNING appointment_id""",
            (customer_id, service_id, normalized)
        )

        appointment_id = cursor.fetchone()["appointment_id"]

        return success(
            "Appointment booked successfully.",
            appointment_id=appointment_id,
            datetime=normalized
        )


@log_tool
def reschedule_appointment(
    appointment_id: int,
    new_datetime: str
):

    new_dt = normalize_datetime(new_datetime)

    if new_dt <= current_time():
        return error("New appointment must be in the future.")

    with get_connection() as conn:

        appointment = conn.execute(
            """SELECT * FROM appointments
            WHERE appointment_id=%s
            AND status='Confirmed'
            FOR UPDATE""",
            (appointment_id,)
        ).fetchone()

        if not appointment:
            return error("Active appointment not found.")

        old_dt = normalize_datetime(appointment["datetime"])
        service_id = appointment["service_id"]

        cursor = conn.execute(
            """UPDATE slots SET is_available=0
            WHERE service_id=%s AND date=%s
            AND time=%s AND is_available=1""",
            (
                service_id,
                new_dt.strftime("%Y-%m-%d"),
                new_dt.strftime("%H:%M")
            )
        )

        if cursor.rowcount == 0:
            return error("New appointment is unavailable.")

        conn.execute(
            """UPDATE slots SET is_available=1
            WHERE service_id=%s AND date=%s AND time=%s""",
            (
                service_id,
                old_dt.strftime("%Y-%m-%d"),
                old_dt.strftime("%H:%M")
            )
        )

        normalized = new_dt.strftime("%Y-%m-%dT%H:%M")

        conn.execute(
            """UPDATE appointments SET datetime=%s
            WHERE appointment_id=%s""",
            (normalized, appointment_id)
        )

        return success(
            "Appointment rescheduled successfully.",
            appointment_id=appointment_id,
            datetime=normalized
        )


@log_tool
def cancel_appointment(appointment_id: int):

    with get_connection() as conn:

        appointment = conn.execute(
            """SELECT * FROM appointments
            WHERE appointment_id=%s
            AND status='Confirmed'
            FOR UPDATE""",
            (appointment_id,)
        ).fetchone()

        if not appointment:
            return error("Active appointment not found.")

        dt = normalize_datetime(appointment["datetime"])

        conn.execute(
            """UPDATE appointments SET status='Cancelled'
            WHERE appointment_id=%s""",
            (appointment_id,)
        )

        conn.execute(
            """UPDATE slots SET is_available=1
            WHERE service_id=%s AND date=%s AND time=%s""",
            (
                appointment["service_id"],
                dt.strftime("%Y-%m-%d"),
                dt.strftime("%H:%M")
            )
        )

        return success(
            "Appointment cancelled successfully.",
            appointment_id=appointment_id
        )


# =====================================
# ORDER TOOLS
# =====================================

@log_tool
def search_orders(
    order_id: int = 0,
    customer_id: int = 0
):

    if order_id and customer_id:

        orders = query(
            """SELECT * FROM orders
            WHERE order_id=%s AND customer_id=%s""",
            (order_id, customer_id)
        )

    elif order_id:

        orders = query(
            "SELECT * FROM orders WHERE order_id=%s",
            (order_id,)
        )

    elif customer_id:

        orders = query(
            "SELECT * FROM orders WHERE customer_id=%s",
            (customer_id,)
        )

    else:
        return error("Order ID or customer ID is required.")

    if not orders:
        return error("No orders found.")

    return success("Orders found.", orders=orders)


@log_tool
def get_order_status(order_id: int):

    orders = query(
        """SELECT order_id, status FROM orders
        WHERE order_id=%s""",
        (order_id,)
    )

    if not orders:
        return error("Order not found.")

    return success(
        "Order status found.",
        order=orders[0]
    )


@log_tool
def update_order_status(order_id: int, status: str):

    return error(
        "Access denied. Only authorized employees "
        "can update order status."
    )


# =====================================
# NOTIFICATION TOOLS
# =====================================

@log_tool
def send_notification(customer_id: int, message: str):

    notification_id = execute(
        """INSERT INTO notifications
        (customer_id, message)
        VALUES (%s, %s)
        RETURNING notification_id""",
        (customer_id, message)
    )

    return success(
        "Notification recorded.",
        notification_id=notification_id,
        simulated=True
    )


@log_tool
def send_confirmation(
    customer_id: int,
    appointment_id: int
):

    appointments = query(
        """SELECT * FROM appointments
        WHERE appointment_id=%s
        AND customer_id=%s
        AND status='Confirmed'""",
        (appointment_id, customer_id)
    )

    if not appointments:
        return error("Active appointment not found.")

    appointment = appointments[0]

    message = (
        f"Your appointment #{appointment_id} is confirmed "
        f"for {appointment['datetime']}."
    )

    return send_notification(customer_id, message)


@log_tool
def send_reminder(appointment_id: int):

    appointments = query(
        """SELECT * FROM appointments
        WHERE appointment_id=%s
        AND status='Confirmed'""",
        (appointment_id,)
    )

    if not appointments:
        return error("Active appointment not found.")

    appointment = appointments[0]

    message = (
        "Reminder: Your appointment is scheduled for "
        f"{appointment['datetime']}."
    )

    return send_notification(
        appointment["customer_id"],
        message
    )


# =====================================
# SUPPORTING TOOLS
# =====================================

@log_tool
def get_services(service_name: str = ""):

    if service_name:

        services = query(
            """SELECT * FROM services
            WHERE name ILIKE %s OR description ILIKE %s""",
            (
                f"%{service_name}%",
                f"%{service_name}%"
            )
        )

    else:

        services = query("SELECT * FROM services")

    if not services:
        return error("The requested service is not available.")

    return success(
        "Services found.",
        services=services,
        currency="JOD"
    )


@log_tool
def create_ticket(customer_id: int, description: str):

    if not description.strip():
        return error("Complaint description is required.")

    ticket_id = execute(
        """INSERT INTO tickets
        (customer_id, description)
        VALUES (%s, %s)
        RETURNING ticket_id""",
        (customer_id, description)
    )

    return success(
        "Complaint registered successfully.",
        ticket_id=ticket_id
    )


@log_tool
def handoff_to_human(
    customer_id: int = 0,
    reason: str = "Customer request"
):

    handoff_id = execute(
        """INSERT INTO handoffs
        (customer_id, reason)
        VALUES (%s, %s)
        RETURNING handoff_id""",
        (customer_id or None, reason)
    )

    return success(
        "Human support request created.",
        handoff_id=handoff_id,
        status="Pending"
    )


TOOLS = [
    search_customer,
    create_customer,
    update_customer,
    get_available_slots,
    book_appointment,
    reschedule_appointment,
    cancel_appointment,
    search_orders,
    get_order_status,
    update_order_status,
    send_notification,
    send_confirmation,
    send_reminder,
    get_services,
    create_ticket,
    handoff_to_human
]


if __name__ == "__main__":

    print("Testing SmartServe AI with Neon...")

    print(get_services())
    print(search_customer(phone="0791234567"))
    print(get_order_status(1020))

    print(f"Total tools: {len(TOOLS)}")
    print("Tools test completed.")
