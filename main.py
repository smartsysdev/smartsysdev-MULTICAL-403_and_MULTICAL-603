import tkinter as tk
from tkinter import ttk
from pyModbusTCP.client import ModbusClient
import threading
import struct
import time

# Конфигурация на Modbus клиенти
MODBUS_HOST = "192.168.172.10"
MODBUS_PORT = 502
SLAVE_IDS = [10, 12, 14, 16, 18, 20]  # Списък със слейв адреси
clients = {id: ModbusClient(MODBUS_HOST, MODBUS_PORT, auto_open=True, unit_id=id) for id in SLAVE_IDS}

# Функция за изход при натискане на клавиша Esc
def on_escape(event=None):
    root.destroy()

# Функция за четене и обработка на регистри
def read_modbus_registers():
    while True:
        for id, client in clients.items():
            if client.open():
                for reg in registers_info:
                    value = client.read_holding_registers(reg["address"], 2)
                    if value:
                        try:
                            raw_value = struct.unpack('>f', struct.pack('>HH', value[0], value[1]))[0]
                            display_text = f"{reg['bg_name']}: {round(raw_value, 4)} {reg['unit']}"
                        except struct.error as e:
                            display_text = "Грешка в данните"
                        labels[id][reg["name"]].config(text=display_text)
                    else:
                        labels[id][reg["name"]].config(text="Грешка при четене")
            else:
                for reg in registers_info:
                    labels[id][reg["name"]].config(text="Няма връзка")
        time.sleep(5)

# Създаване на Tkinter GUI
root = tk.Tk()
root.title("Панел за Топломери")
root.geometry("800x600")  # Задаване на размерите на прозореца

registers_info = [
    {"address": 0, "name": "Flow 1", "bg_name": "Поток 1", "unit": "m³/h", "type": "float"},
    {"address": 2, "name": "Flow 2", "bg_name": "Поток 2", "unit": "m³/h", "type": "float"},
    {"address": 4, "name": "Actual Power", "bg_name": "Актуална мощност", "unit": "W", "type": "float"},
    {"address": 20, "name": "Heat Energy E1", "bg_name": "Топлинна енергия E1", "unit": "kWh", "type": "float"},
    {"address": 24, "name": "Cooling Energy E3", "bg_name": "Охлаждаща енергия E3", "unit": "kWh", "type": "float"},
    {"address": 6, "name": "Temp. 1 Inlet", "bg_name": "Температура на входа", "unit": "°C", "type": "float"},
    {"address": 8, "name": "Temp. 2 Outlet", "bg_name": "Температура на изхода", "unit": "°C", "type": "float"},
    # Допълнителни регистри могат да бъдат добавени тук
]

labels = {id: {} for id in SLAVE_IDS}
for column, id in enumerate(SLAVE_IDS):
    frame = ttk.LabelFrame(root, text=f"Топломер {id}", padding=(10, 10))
    frame.grid(row=0, column=column, padx=10, pady=5, sticky="nsew")
    for row, reg in enumerate(registers_info, start=1):
        labels[id][reg["name"]] = ttk.Label(frame, text=f"{reg['bg_name']}: Loading...", font=("Arial", 12))
        labels[id][reg["name"]].grid(row=row, column=0, sticky="w")

# Стартиране на обновяването във фонов режим
threading.Thread(target=read_modbus_registers, daemon=True).start()

# Изпълнение на графичния интерфейс
root.mainloop()