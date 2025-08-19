import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

conn = mysql.connector.connect(
    host="localhost",
    user="tracker",
    password="12345",
    database="water_tracker"
)
cursor = conn.cursor()

def add_usage():
    device = entry_device.get()
    try:
        flow = float(entry_flow.get())
        duration = float(entry_duration.get())
    except ValueError:
        messagebox.showerror("Hata", "Debi ve süre sayısal olmalı!")
        return

    total = flow * duration

    cursor.execute(
        "INSERT INTO usages (device_name, flow_rate, duration, total_liters) VALUES (%s, %s, %s, %s)",
        (device, flow, duration, total)
    )
    conn.commit()
    messagebox.showinfo("Başarılı", f"{device} için {total:.2f} litre kaydedildi.")
    show_data()

def show_data():
    for row in tree.get_children():
        tree.delete(row)

    cursor.execute("SELECT id, device_name, flow_rate, duration, total_liters, usage_date FROM usages")
    for row in cursor.fetchall():
        tree.insert("", tk.END, values=row)

def show_graph():
    cursor.execute("SELECT device_name, SUM(total_liters) FROM usages GROUP BY device_name")
    data = cursor.fetchall()
    
    if not data:
        messagebox.showwarning("Uyarı", "Grafik için veri yok!")
        return

    devices = [d[0] for d in data]
    liters = [d[1] for d in data]

    fig, ax = plt.subplots(figsize=(5, 4))
    ax.bar(devices, liters)
    ax.set_title("Cihazlara Göre Su Tüketimi (L)")
    ax.set_ylabel("Litre")

    for widget in frame_graph.winfo_children():
        widget.destroy()

    canvas = FigureCanvasTkAgg(fig, master=frame_graph)
    canvas.draw()
    canvas.get_tk_widget().pack()

root = tk.Tk()
root.title("Water Usage Tracker")

frame_input = tk.Frame(root, padx=10, pady=10)
frame_input.pack(fill="x")

tk.Label(frame_input, text="Cihaz Adı:").grid(row=0, column=0, padx=5, pady=5)
entry_device = tk.Entry(frame_input)
entry_device.grid(row=0, column=1, padx=5, pady=5)

tk.Label(frame_input, text="Debi (L/dk):").grid(row=1, column=0, padx=5, pady=5)
entry_flow = tk.Entry(frame_input)
entry_flow.grid(row=1, column=1, padx=5, pady=5)

tk.Label(frame_input, text="Süre (dk):").grid(row=2, column=0, padx=5, pady=5)
entry_duration = tk.Entry(frame_input)
entry_duration.grid(row=2, column=1, padx=5, pady=5)

tk.Button(frame_input, text="Kaydet", command=add_usage).grid(row=3, column=0, columnspan=2, pady=10)

frame_table = tk.Frame(root, padx=10, pady=10)
frame_table.pack(fill="both", expand=True)

columns = ("ID", "Cihaz", "Debi", "Süre", "Toplam (L)", "Tarih")
tree = ttk.Treeview(frame_table, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=100)
tree.pack(fill="both", expand=True)

frame_graph = tk.Frame(root, padx=10, pady=10)
frame_graph.pack(fill="both", expand=True)

tk.Button(root, text="Verileri Göster", command=show_data).pack(pady=5)
tk.Button(root, text="Grafik Göster", command=show_graph).pack(pady=5)

root.mainloop()
