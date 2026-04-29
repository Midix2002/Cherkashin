import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime

class CurrencyConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter")
        self.history = []
        self.load_history()
        self.api_key = "YOUR_API_KEY"  # Замените на ваш ключ
        self.setup_ui()

    def setup_ui(self):
        # Выбор валюты «из»
        tk.Label(self.root, text="Из валюты:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.from_var = tk.StringVar(value="USD")
        from_combo = ttk.Combobox(self.root, textvariable=self.from_var,
                           values=["USD", "EUR", "RUB", "GBP", "JPY"], state="readonly")
        from_combo.grid(row=0, column=1, padx=5, pady=5)

        # Выбор валюты «в»
        tk.Label(self.root, text="В валюту:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.to_var = tk.StringVar(value="RUB")
        to_combo = ttk.Combobox(self.root, textvariable=self.to_var,
                     values=["USD", "EUR", "RUB", "GBP", "JPY"], state="readonly")
        to_combo.grid(row=1, column=1, padx=5, pady=5)

        # Поле ввода суммы
        tk.Label(self.root, text="Сумма:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.amount_entry = tk.Entry(self.root)
        self.amount_entry.grid(row=2, column=1, padx=5, pady=5)

        # Кнопка конвертации
        tk.Button(self.root, text="Конвертировать", command=self.convert).grid(row=3, column=0, columnspan=2, padx=5, pady=5)

        # Результат
        self.result_label = tk.Label(self.root, text="Результат: ")
        self.result_label.grid(row=4, column=0, columnspan=2, padx=5, pady=5)

        # Таблица истории
        self.tree = ttk.Treeview(self.root, columns=("From", "To", "Amount", "Result", "Date"), show="headings")
        self.tree.heading("From", text="Из")
        self.tree.heading("To", text="В")
        self.tree.heading("Amount", text="Сумма")
        self.tree.heading("Result", text="Результат")
        self.tree.heading("Date", text="Дата")
        self.tree.grid(row=5, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")

        # Прокрутка для таблицы
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=5, column=2, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.update_history_display()

    def get_exchange_rate(self, from_currency, to_currency):
        try:
            url = f"https://api.exchangerate-api.com/v4/latest/{from_currency}"
            response = requests.get(url)
            data = response.json()
            if to_currency in data["rates"]:
                return data["rates"][to_currency]
            else:
                messagebox.showerror("Ошибка", "Валюта не найдена")
                return None
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить курс: {e}")
            return None

    def convert(self):
        try:
            amount = float(self.amount_entry.get())
            if amount <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное число")
            return

        from_curr = self.from_var.get()
        to_curr = self.to_var.get()

        rate = self.get_exchange_rate(from_curr, to_curr)
        if rate is None:
            return

        result = amount * rate
        self.result_label.config(text=f"Результат: {result:.2f} {to_curr}")

        # Добавляем в историю
        record = {
            "from": from_curr,
            "to": to_curr,
            "amount": amount,
            "result": result,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.history.append(record)
        self.save_history()
        self.update_history_display()

    def save_history(self):
        with open("history.json", "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=4)

    def load_history(self):
        if os.path.exists("history.json"):
            with open("history.json", "r", encoding="utf-8") as f:
                self.history = json.load(f)
        else:
            self.history = []

    def update_history_display(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for record in self.history:
            self.tree.insert("", "end", values=(
                record["from"],
                record["to"],
                f"{record['amount']:.2f}",
                f"{record['result']:.2f}",
                record["date"]
            ))

if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverter(root)
    root.mainloop()
