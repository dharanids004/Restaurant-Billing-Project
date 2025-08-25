
import tkinter as tk
from tkinter import ttk, messagebox
from utils.calculator import compute_totals
from utils import db_utils
import datetime, json, os

db_utils.init_db(menu_csv_path=str(os.path.join('data','menu.csv')))

root = tk.Tk()
root.title('Restaurant Billing (Tkinter)')

label = tk.Label(root, text='Simple Tkinter Billing App', font=('Arial', 16))
label.pack(pady=10)

def open_streamlit_hint():
    import webbrowser
    webbrowser.open('http://localhost:8501')

btn = ttk.Button(root, text='Open Streamlit UI (if running)', command=open_streamlit_hint)
btn.pack(pady=8)

root.mainloop()
