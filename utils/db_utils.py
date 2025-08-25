
import sqlite3
from pathlib import Path
import csv, json

BASE = Path(__file__).resolve().parent.parent
DB_PATH = BASE / 'db' / 'restaurant.db'

def init_db(menu_csv_path=None):
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS menu (id INTEGER PRIMARY KEY, name TEXT, category TEXT, price REAL, gst_percent REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS orders (id TEXT PRIMARY KEY, mode TEXT, subtotal REAL, gst REAL, discount REAL, total REAL, payment_method TEXT, timestamp TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS order_items (order_id TEXT, item_id INTEGER, name TEXT, qty INTEGER, price REAL)''')
    conn.commit()
    # populate menu from CSV if empty
    c.execute('SELECT COUNT(*) FROM menu')
    if c.fetchone()[0] == 0 and menu_csv_path:
        with open(menu_csv_path, newline='', encoding='utf-8') as f:
            r = csv.DictReader(f)
            for row in r:
                c.execute('INSERT INTO menu (id,name,category,price,gst_percent) VALUES (?,?,?,?,?)',
                          (int(row['id']), row['name'], row.get('category',''), float(row['price']), float(row.get('gst_percent',5.0))))
    conn.commit()
    conn.close()

def load_menu():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT id,name,category,price,gst_percent FROM menu ORDER BY id')
    rows = c.fetchall()
    conn.close()
    return [{'id':r[0],'name':r[1],'category':r[2],'price':r[3],'gst_percent':r[4]} for r in rows]

def save_order(order):
    # order: dict with bill_id, mode, items, subtotal,gst,discount,total,payment_method,timestamp
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('INSERT OR REPLACE INTO orders (id,mode,subtotal,gst,discount,total,payment_method,timestamp) VALUES (?,?,?,?,?,?,?,?)',
              (order['bill_id'], order['mode'], order['subtotal'], order['gst'], order['discount'], order['total'], order['payment_method'], order['timestamp']))
    for it in order.get('items',[]):
        c.execute('INSERT INTO order_items (order_id,item_id,name,qty,price) VALUES (?,?,?,?,?)',
                  (order['bill_id'], int(it.get('id',0)), it.get('name',''), int(it.get('qty',1)), float(it.get('price',0.0))))
    conn.commit()
    conn.close()

def export_orders_csv(out_path):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM orders')
    orders = c.fetchall()
    with open(out_path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['id','mode','subtotal','gst','discount','total','payment_method','timestamp'])
        for o in orders:
            w.writerow(o)
    conn.close()

def export_order_items_csv(out_path):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM order_items')
    items = c.fetchall()
    with open(out_path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['order_id','item_id','name','qty','price'])
        for it in items:
            w.writerow(it)
    conn.close()

def load_sample_bills(json_path):
    with open(json_path, 'r', encoding='utf-8') as f:
        return json.load(f)
