
import streamlit as st
from utils import db_utils
from utils.calculator import compute_totals
import pandas as pd
import datetime, json, os, uuid

st.set_page_config(page_title='Restaurant Billing — Wizard UI', layout='wide')

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR = os.path.join(BASE, 'data')
EXPORT_DIR = os.path.join(BASE, 'exports')
DB_PATH = os.path.join(BASE, 'db', 'restaurant.db')
os.makedirs(EXPORT_DIR, exist_ok=True)

# init db and menu
db_utils.init_db(menu_csv_path=os.path.join(DATA_DIR, 'menu.csv'))
MENU = db_utils.load_menu()

if 'step' not in st.session_state:
    st.session_state.step = 1
if 'order' not in st.session_state:
    st.session_state.order = []  # list of dicts {id,name,qty,price}

st.title('🍽️ Restaurant Billing — Wizard UI')
st.write('Fast multi-step order flow for a modern cashier')

# navigation buttons
col1, col2, col3, col4 = st.columns([1,1,1,1])
with col1:
    if st.button('Step 1'):
        st.session_state.step = 1
with col2:
    if st.button('Step 2'):
        st.session_state.step = 2
with col3:
    if st.button('Step 3'):
        st.session_state.step = 3
with col4:
    if st.button('Step 4'):
        st.session_state.step = 4

# Step implementations
def next_step():
    st.session_state.step = min(4, st.session_state.step + 1)
def prev_step():
    st.session_state.step = max(1, st.session_state.step - 1)

if st.session_state.step == 1:
    st.header('Step 1 — Select Mode')
    st.subheader('Mode')
    mode = st.radio('', ['DINE_IN', 'TAKEAWAY'], index=0)
    st.session_state.mode = mode
    st.text_input('Table (Dine-In) - optional', key='table')
    st.button('Next', on_click=next_step)

elif st.session_state.step == 2:
    st.header('Step 2 — Select Items')
    cols = st.columns(3)
    # show menu with quantity selectors
    for i, m in enumerate(MENU):
        with cols[i % 3]:
            st.write(f"**{m['name']}** — ₹{m['price']}")
            q = st.number_input(f"qty_{m['id']}", min_value=0, value=0, step=1, key=f"qty_{m['id']}")
            if st.button(f"Add {m['name']}", key=f"add_{m['id']}"):
                if q > 0:
                    # add to order or update qty
                    exists = next((it for it in st.session_state.order if it['id']==m['id']), None)
                    if exists:
                        exists['qty'] += q
                    else:
                        st.session_state.order.append({'id':m['id'], 'name':m['name'], 'price':m['price'], 'qty':q})
                    st.success(f"Added {q} x {m['name']}")
    st.write('---')
    st.write('Current Order:')
    if st.session_state.order:
        df = pd.DataFrame([{'Item':it['name'],'Qty':it['qty'],'Price':it['price'],'Total':it['qty']*it['price']} for it in st.session_state.order])
        st.table(df)
    else:
        st.info('No items selected yet.')
    st.button('Back', on_click=prev_step); st.button('Next', on_click=next_step)

elif st.session_state.step == 3:
    st.header('Step 3 — GST & Discount')
    gst = st.number_input('GST (%)', min_value=0.0, max_value=100.0, value=5.0, step=0.5, key='gst')
    discount_type = st.selectbox('Discount Type', ['None','Absolute','Percent'])
    discount_val = 0.0
    if discount_type == 'Absolute':
        discount_val = st.number_input('Discount Amount (₹)', min_value=0.0, value=0.0, step=1.0, key='discount_abs')
    elif discount_type == 'Percent':
        discount_pct = st.number_input('Discount (%)', min_value=0.0, max_value=100.0, value=0.0, step=0.5, key='discount_pct')
        # percent will be applied later to subtotal
        st.session_state._discount_pct = discount_pct
    st.button('Back', on_click=prev_step); st.button('Next', on_click=next_step)

elif st.session_state.step == 4:
    st.header('Step 4 — Payment & Bill')
    payment = st.selectbox('Payment Method', ['Cash','Card','UPI'], index=0)
    if not st.session_state.order:
        st.warning('No items selected — edge case (empty order)')
    # compute totals
    subtotal = sum([it['qty']*it['price'] for it in st.session_state.order])
    gst_pct = float(st.session_state.get('gst', 5.0))
    gst_amt = round(subtotal * gst_pct / 100.0, 2)
    discount_amt = 0.0
    if st.session_state.get('_discount_pct', 0.0):
        discount_amt = round(subtotal * float(st.session_state['_discount_pct']) / 100.0, 2)
    # absolute discount if provided
    discount_abs = float(st.session_state.get('discount_abs', 0.0))
    discount_amt = round(discount_amt + discount_abs, 2)
    total = round(subtotal + gst_amt - discount_amt, 2)
    st.subheader('Itemized Bill')
    if st.session_state.order:
        df = pd.DataFrame([{'Item':it['name'],'Qty':it['qty'],'Price':it['price'],'Total':it['qty']*it['price']} for it in st.session_state.order])
        st.table(df)
    st.write(f"Subtotal: ₹{subtotal}")
    st.write(f"GST ({gst_pct}%): ₹{gst_amt}")
    st.write(f"Discount: -₹{discount_amt}")
    st.write(f"**Grand Total: ₹{total}**")
    st.write(f"Payment Method: {payment}")
    if st.button('Save Bill'):
        bill_id = f"B{int(datetime.datetime.now().timestamp())}"
        bill = {
            'bill_id': bill_id,
            'mode': st.session_state.get('mode','DINE_IN'),
            'items': st.session_state.order,
            'subtotal': subtotal,
            'gst': gst_amt,
            'discount': discount_amt,
            'total': total,
            'payment_method': payment,
            'timestamp': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        # save to db and export json
        db_utils.save_order(bill)
        outp = os.path.join(EXPORT_DIR, f"{bill_id}.json")
        with open(outp,'w',encoding='utf-8') as f:
            json.dump(bill,f,indent=2)
        st.success(f"Saved bill {bill_id} (also exported to exports/{bill_id}.json)")
        # clear order for next customer
        st.session_state.order = []
    if st.button('Back'):
        prev_step()

# Sidebar: Reports
st.sidebar.header('Reports & Exports')
if st.sidebar.button('Export Orders CSV'):
    db_utils.export_orders_csv(os.path.join(EXPORT_DIR, 'orders_export.csv'))
    st.sidebar.success('orders_export.csv created in exports/')
if st.sidebar.button('Export Order Items CSV'):
    db_utils.export_order_items_csv(os.path.join(EXPORT_DIR, 'order_items_export.csv'))
    st.sidebar.success('order_items_export.csv created in exports/')
if st.sidebar.button('Load Sample Bills into DB'):
    sample_path = os.path.join(DATA_DIR, 'sample_bills.json')
    samples = db_utils.load_sample_bills(sample_path)
    for s in samples:
        try:
            db_utils.save_order(s)
        except Exception:
            pass
    st.sidebar.success('Loaded sample bills into DB.')

