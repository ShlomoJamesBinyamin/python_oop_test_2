import datetime
import sys

from db_files.create_query import CreateQuery
from db_files.select_query import SelectQuery
from db_files.write_query import WriteQuery
from log_files.logger import log

db = "sys_db_file.db"


def setup():
    """run once at program start to create all tables"""
    create_table_customers()
    create_table_shows()
    create_table_tickets()
    log.info("DATABASE SETUP COMPLETE")
    # reset_shows_table()
    # synthetic_data()


def create_table_customers():
    query = """
        CREATE TABLE IF NOT EXISTS customers (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name       TEXT    NOT NULL,
            last_name        TEXT    NOT NULL,
            email            TEXT    NOT NULL UNIQUE,
            delivery_address TEXT    NOT NULL,
            account_type     TEXT    NOT NULL DEFAULT 'regular',
            discount         REAL             DEFAULT 0,
            vouchers         TEXT             DEFAULT '[]',
            saved_payment    TEXT             DEFAULT '[]'
        );
    """
    try:
        CreateQuery(db).run(query)
        log.info("TABLE customers CREATED")
    except Exception as e:
        log.error(f"TABLE customers FAILED: {e}")


def create_table_shows():
    query = """
        CREATE TABLE IF NOT EXISTS shows (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT    NOT NULL,
            ticket_price  REAL    NOT NULL,
            date          TEXT    NOT NULL,
            tickets_limit INTEGER NOT NULL,
            sits          INTEGER NOT NULL,
            rows          INTEGER NOT NULL,
            ticket_sold   TEXT             DEFAULT '[]',
            vouchers      TEXT             DEFAULT '{}'
        );
    """
    try:
        CreateQuery(db).run(query)
        log.info("TABLE shows CREATED")
    except Exception as e:
        log.error(f"TABLE shows FAILED: {e}")


def create_table_tickets():
    query = """
        CREATE TABLE IF NOT EXISTS tickets (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            show_name      TEXT    NOT NULL,
            price          REAL    NOT NULL,
            sit            INTEGER NOT NULL,
            row            INTEGER NOT NULL,
            customer_id    INTEGER NOT NULL,
            show_date      TEXT    NOT NULL,
            purchase_date  TEXT    NOT NULL,
            payment_method TEXT    NOT NULL,
            ticket_type    TEXT    NOT NULL DEFAULT 'regular'
        );
    """
    try:
        CreateQuery(db).run(query)
        log.info("TABLE tickets CREATED")
    except Exception as e:
        log.error(f"TABLE tickets FAILED: {e}")


def insert_customer(f_name="NaHN", l_name="NaHN", email="NaHN",
                    address="NaHN", account_type="regular"):
    query = """
        INSERT INTO customers (first_name, last_name, email, delivery_address, account_type)
        VALUES (?, ?, ?, ?, ?)
    """
    try:
        WriteQuery(db).run(query, (f_name, l_name, email, address, account_type))
        log.info("CUSTOMER INSERTED")
    except Exception as e:
        log.error(f"CUSTOMER INSERT FAILED: {e}")


def insert_show(name="NaHN", date="NaHN", price=0.0,
                limit=0, sits=10, rows=10):
    query = """
        INSERT INTO shows (name, ticket_price, date, tickets_limit, sits, rows)
        VALUES (?, ?, ?, ?, ?, ?)
    """
    try:
        WriteQuery(db).run(query, (name, price, date, limit, sits, rows))
        log.info("SHOW INSERTED")
    except Exception as e:
        log.error(f"SHOW INSERT FAILED: {e}")


def insert_ticket(show_name="NaHN", price=0.0, sit=0, row=0,
                  customer_id=0, show_date="NaHN",
                  purchase_date=str(datetime.datetime.now()),
                  payment_method="NaHN", ticket_type="regular"):
    query = """
        INSERT INTO tickets
            (show_name, price, sit, row, customer_id, show_date,
             purchase_date, payment_method, ticket_type)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    try:
        WriteQuery(db).run(query, (show_name, price, sit, row, customer_id,
                                   show_date, purchase_date, payment_method, ticket_type))
        log.info("TICKET INSERTED")
    except Exception as e:
        log.error(f"TICKET INSERT FAILED: {e}")


def select_all_customers():
    try:
        SelectQuery(db).run("SELECT * FROM customers")
        log.info("ALL CUSTOMERS SELECTED")
    except Exception as e:
        log.error(f"CUSTOMER SELECTION FAILED: {e}")


def select_all_shows():
    try:
        SelectQuery(db).run("SELECT * FROM shows")
        log.info("ALL SHOWS SELECTED")
    except Exception as e:
        log.error(f"SHOW SELECTION FAILED: {e}")


def select_all_tickets():
    try:
        SelectQuery(db).run("SELECT * FROM tickets")
        log.info("ALL TICKETS SELECTED")
    except Exception as e:
        log.error(f"TICKET SELECTION FAILED: {e}")


def synthetic_data():
    """puts synthetic data in DB"""
    try:
        query ="""INSERT INTO shows (name, ticket_price, date, tickets_limit, sits, rows) VALUES 
('Candlelight: Vivaldi Tribute at Krieger Auditorium', '180.0', '2026-06-10', 500, 25, 20),
('Pe''er Tasi Live at Yarkon Park', '250.0', '2026-06-15', 1000, 50, 20),
('Action Premiere at Planet Cinema Haifa', '45.0', '2026-06-18', 150, 15, 10),
('Sci-Fi Feature at Hot Cinema Kiryat Bialik', '48.0', '2026-06-22', 120, 12, 10),
('Indie Film Fest at Movieland Haifa', '55.0', '2026-06-25', 200, 20, 10),
('Candlelight: Queen Tribute at Krieger Auditorium', '190.0', '2026-07-01', 500, 25, 20),
('Summer Concert at Yarkon Park', '220.0', '2026-07-05', 1000, 50, 20),
('Movie Marathon at Planet Cinema Haifa', '60.0', '2026-07-10', 150, 15, 10),
('Standup Comedy Night at Hot Cinema Kiryat Bialik', '85.0', '2026-07-14', 120, 12, 10),
('Classic Cinema Evening at Movieland Haifa', '40.0', '2026-07-20', 200, 20, 10),
('Jazz under the Stars at Krieger Auditorium', '150.0', '2026-07-25', 500, 25, 20),
('Rock Festival at Yarkon Park', '300.0', '2026-08-02', 1000, 50, 20),
('Thriller Double Feature at Planet Cinema Haifa', '70.0', '2026-08-08', 150, 15, 10),
('Midnight Screening at Hot Cinema Kiryat Bialik', '48.0', '2026-08-12', 120, 12, 10),
('Local Theater Production at Movieland Haifa', '95.0', '2026-08-18', 200, 20, 10),
('Symphony Orchestra at Krieger Auditorium', '210.0', '2026-08-24', 500, 25, 20),
('Electronic Music Night at Yarkon Park', '180.0', '2026-08-30', 1000, 50, 20),
('Family Movie Morning at Planet Cinema Haifa', '35.0', '2026-09-05', 150, 15, 10),
('Romantic Comedy Premiere at Hot Cinema Kiryat Bialik', '48.0', '2026-09-10', 120, 12, 10),
('Documentary Screening at Movieland Haifa', '45.0', '2026-09-15', 200, 20, 10);"""
        WriteQuery(db).run(query)
    except Exception as e:
        log.error(f"SYNTHETIC DATA INSERTION FAILED: {e}")


def reset_shows_table() -> bool:
    """Deletes all records from the shows table and resets the auto-increment ID."""
    queries = [
        "DELETE FROM shows;",
        "DELETE FROM sqlite_sequence WHERE name='shows';"
    ]

    log.info("TRYING: RESETTING TABLE shows AND ID SEQUENCE")
    try:
        for query in queries:
            WriteQuery(db).run(query)
        log.info("TABLE shows RESET SUCCESSFULLY")
        return True
    except Exception as e:
        log.error(f"TABLE shows RESET FAILED: {e}")
        return False


setup()
