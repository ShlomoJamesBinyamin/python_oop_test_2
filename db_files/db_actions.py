import json
from classes.Tickets import VIPTicket, RegTicket
from db_files.select_query import SelectQuery
from db_files.write_query import WriteQuery
from log_files.logger import log
from classes.ITicket import ITicket
from classes.Customers import Customers
from classes.Show import Show

db = "sys_db_file.db"

# ══════════════════════════════════════════════════════════
#  CUSTOMER
# ══════════════════════════════════════════════════════════

def insert_customer(customer: Customers) -> bool:
    """insert customer into db"""
    query = """
        INSERT INTO customers
            (first_name, last_name, email, delivery_address, account_type, discount)
        VALUES (?, ?, ?, ?, ?, ?)
    """
    try:
        wq = WriteQuery(db)
        wq.run(query, (
            customer.first_name, customer.last_name,
            customer.email, customer.delivery_address,
            customer.account_type, customer.discount
        ))
        customer.id = wq.lastrowid
        log.info(f"CUSTOMER INSERTED: {customer.fullname} id={customer.id}")
        return True
    except Exception as e:
        log.error(f"CUSTOMER INSERT FAILED: {e}")
        return False


def search_customer(first: str = "", last: str = "",
                    has_id: int = None) -> Customers | None:
    """search customer in DB by full name or id"""
    try:
        if has_id:
            result = SelectQuery(db).run(
                "SELECT * FROM customers WHERE id = ?", (has_id,))
        elif first and last:
            result = SelectQuery(db).run(
                "SELECT * FROM customers WHERE first_name=? AND last_name=?",
                (first, last))
        else:
            return None
        return row_to_customer(result[0]) if result else None
    except Exception as e:
        log.error(f"search_customer error: {e}")
        return None


def exist_customer(first: str = "", last: str = "",
                   has_id: int = None) -> bool:
    return search_customer(first, last, has_id) is not None


def update_customer(customer: Customers) -> bool:
    """updates customer details after changes"""
    query = """
        UPDATE customers
        SET first_name=?, last_name=?, email=?,
            delivery_address=?, account_type=?,
            discount=?, vouchers=?, saved_payment=?
        WHERE id=?
    """
    try:
        vouchers_json = json.dumps([v.get_name() for v in customer.vouchers])
        WriteQuery(db).run(query, (
            customer.first_name, customer.last_name, customer.email,
            customer.delivery_address, customer.account_type,
            customer.discount, vouchers_json,
            customer.saved_payment, customer.id
        ))
        log.info(f"CUSTOMER UPDATED: {customer.fullname}")
        return True
    except Exception as e:
        log.error(f"CUSTOMER UPDATE FAILED: {e}")
        return False


def row_to_customer(row: tuple) -> Customers | None:
    """map row into customer object"""
    if not row:
        return None
    try:
        customer = Customers(
            first_name       = row[1],
            last_name        = row[2],
            email            = row[3],
            delivery_address = row[4],
            account_type     = row[5],
            discount         = row[6],
        )
        customer.id = row[0]
        raw_vouchers = json.loads(row[7]) if row[7] else []
        customer.vouchers = _resolve_vouchers(raw_vouchers)
        customer.tickets = _load_ticket_ids(customer.id)
        customer.saved_payment = row[8] if row[8] not in (None, '[]', '') else None
        return customer
    except Exception as e:
        log.error(f"row_to_customer error: {e}")
        return None


def _resolve_vouchers(names: list) -> list:
    """Convert list of voucher name strings into list of IVoucher objects."""
    from classes.Vouchers import AVAILABLE_VOUCHERS
    name_map = {v.get_name(): v for v in AVAILABLE_VOUCHERS.values()}
    result = []
    for item in names:
        if hasattr(item, 'get_name'):
            result.append(item)
        elif isinstance(item, str):
            v = name_map.get(item)
            if v:
                result.append(v)
            else:
                log.error(f"Unknown voucher name: '{item}'")
    return result


def _load_ticket_ids(customer_id: int) -> list:
    """return list[int] of ticket ids owned by customer."""
    try:
        result = SelectQuery(db).run(
            "SELECT id FROM tickets WHERE customer_id=?", (customer_id,))
        return [row[0] for row in result] if result else []
    except Exception as e:
        log.error(f"_load_ticket_ids error: {e}")
        return []


# ══════════════════════════════════════════════════════════
#  TICKET
# ══════════════════════════════════════════════════════════

def insert_ticket(ticket: ITicket) -> bool:
    """Insert a ticket into db."""
    query = """
        INSERT INTO tickets
            (show_name, price, sit, row, customer_id, show_date,
             purchase_date, payment_method, ticket_type)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    try:
        wq = WriteQuery(db)
        wq.run(query, (
            ticket.show_name, ticket.base_price,
            ticket.sit, ticket.row,
            ticket.customer.id,
            ticket.show_date, ticket.purchase_date,
            ticket.payment_method,
            ticket.type
        ))
        ticket.id = wq.lastrowid
        log.info(f"TICKET INSERTED id={ticket.id}")
        return True
    except Exception as e:
        log.error(f"TICKET INSERT FAILED: {e}")
        return False


def search_ticket(has_id: int = None,
                  customer_id: int = None):
    """saerch DB for ticket by id or customer.id"""
    try:
        if has_id:
            result = SelectQuery(db).run(
                "SELECT * FROM tickets WHERE id=?", (has_id,))
            return row_to_ticket(result[0]) if result else None
        elif customer_id:
            result = SelectQuery(db).run(
                "SELECT * FROM tickets WHERE customer_id=?", (customer_id,))
            return [row_to_ticket(r) for r in result] if result else []
        return None
    except Exception as e:
        log.error(f"search_ticket error: {e}")
        return None


def load_tickets(customer: Customers) -> list:
    """Return full ITicket objects for a customer."""
    try:
        result = SelectQuery(db).run(
            "SELECT * FROM tickets WHERE customer_id=?", (customer.id,))
        if not result:
            return []
        return [t for r in result if (t := row_to_ticket(r, customer)) is not None]
    except Exception as e:
        log.error(f"load_tickets error: {e}")
        return []

def delete_ticket(ticket_id: int) -> bool:
    """Permanently remove a ticket row from the DB.
    Called by go_to_show after the customer watches the show."""
    try:
        WriteQuery(db).run(
            "DELETE FROM tickets WHERE id=?", (ticket_id,))
        log.info(f"TICKET DELETED FROM DB: id={ticket_id}")
        return True
    except Exception as e:
        log.error(f"TICKET DELETE FAILED: {e}")
        return False


def row_to_ticket(row: tuple, customer_obj: Customers = None) -> ITicket | None:
    """map row to ticket, return a ticket object"""
    if not row:
        return None
    try:
        customer = customer_obj or search_customer(has_id=row[5])
        if not customer:
            return None
        # Schema: id(0) show_name(1) price(2) sit(3) row(4) customer_id(5)
        #         show_date(6) purchase_date(7) payment_method(8) ticket_type(9)
        kwargs = dict(
            show_name      = row[1],
            price          = float(row[2]),
            sit            = row[3],
            row            = row[4],
            customer       = customer,
            show_date      = row[6],
            payment_method = row[8],
            ticket_type    = row[9],
        )
        ticket = VIPTicket(**kwargs) if row[9] == "vip" else RegTicket(**kwargs)
        ticket.id            = row[0]
        ticket.purchase_date = row[7]
        return ticket
    except Exception as e:
        log.error(f"row_to_ticket error: {e}")
        return None


# ══════════════════════════════════════════════════════════
#  SHOW
# ══════════════════════════════════════════════════════════

def insert_show(show: Show) -> bool:
    """inserts show into DB"""
    query = """
        INSERT INTO shows (name, ticket_price, date, tickets_limit, sits, rows)
        VALUES (?, ?, ?, ?, ?, ?)
    """
    try:
        wq = WriteQuery(db)
        wq.run(query, (
            show.name, show.ticket_price, show.date,
            show.tickets_limit,
            len(show.map[0]) if show.map else 0,
            len(show.map)    if show.map else 0,
        ))
        show.id = wq.lastrowid
        log.info(f"SHOW INSERTED: {show.name} id={show.id}")
        return True
    except Exception as e:
        log.error(f"SHOW INSERT FAILED: {e}")
        return False


def search_show(name: str = "", has_id: int = None) -> Show | None:
    """search show in db by name or id. return an object """
    try:
        if has_id:
            result = SelectQuery(db).run(
                "SELECT * FROM shows WHERE id=?", (has_id,))
        elif name:
            result = SelectQuery(db).run(
                "SELECT * FROM shows WHERE name LIKE ?", (f"%{name}%",))
        else:
            return None
        return row_to_show(result[0]) if result else None
    except Exception as e:
        log.error(f"search_show error: {e}")
        return None


def update_show(show: Show) -> bool:
    """update show details after changes"""
    query = """
        UPDATE shows
        SET name=?, ticket_price=?, date=?, tickets_limit=?,
            ticket_sold=?, vouchers=?
        WHERE id=?
    """
    try:
        WriteQuery(db).run(query, (
            show.name, show.ticket_price, show.date,
            show.tickets_limit,
            json.dumps(show.tickets_sold_ids()),
            json.dumps(show.vouchers),
            show.id
        ))
        log.info(f"SHOW UPDATED: {show.name}")
        return True
    except Exception as e:
        log.error(f"SHOW UPDATE FAILED: {e}")
        return False


def show_all_shows() -> list:
    """prints all shows from DB"""
    try:
        result = SelectQuery(db).run("SELECT * FROM shows ORDER BY date")
        return [row_to_show(r) for r in result] if result else []
    except Exception as e:
        log.error(f"show_all_shows error: {e}")
        return []


def filter_show(date: str = "", price: float = 0.0):
    """filter show by date and price."""
    shows_date, shows_price = [], []
    try:
        if date:
            r = SelectQuery(db).run("SELECT * FROM shows WHERE date=?", (date,))
            shows_date = [row_to_show(x) for x in r] if r else []
        if price:
            r = SelectQuery(db).run("SELECT * FROM shows WHERE ticket_price=?", (price,))
            shows_price = [row_to_show(x) for x in r] if r else []
    except Exception as e:
        log.error(f"filter_show error: {e}")
    return shows_date, shows_price


def row_to_show(row: tuple) -> Show | None:
    """map row to show object"""
    if not row:
        return None
    try:
        show = Show(
            name          = row[1],
            price         = float(row[2]),
            date          = row[3],
            tickets_limit = row[4],
            sits          = row[5],
            rows          = row[6],
        )
        show.id = row[0]
        ticket_ids = json.loads(row[7]) if row[7] else []
        tickets = [t for tid in ticket_ids if (t := search_ticket(has_id=tid)) is not None]
        show.load_tickets_from_db(tickets)
        show.load_vouchers_from_db(json.loads(row[8]) if row[8] else {})
        return show
    except Exception as e:
        log.error(f"row_to_show error: {e}")
        return None
