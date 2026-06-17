import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
from datetime import datetime
from pathlib import Path
import os

from src.database import init_db, add_applicant, get_all_applicants, get_applicant

# Initialize database
init_db()

class ApplicantApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Регистрация абитуриентов")
        self.root.geometry("800x600")
        
        # Create notebook tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Main form tab
        self.form_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.form_tab, text="Форма заявления")
        
        # Create form fields
        self.create_form_fields()
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Готово. Нажмите 'Регистрация' для сохранения.")
        self.status_bar = ttk.Label(root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Buttons frame
        self.buttons_frame = ttk.Frame(root)
        self.buttons_frame.pack(pady=10)
        
        # Register button
        self.register_btn = ttk.Button(self.buttons_frame, text="Регистрация", command=self.register_applicant)
        self.register_btn.pack(side=tk.LEFT, padx=5)
        
        # Clear button
        self.clear_btn = ttk.Button(self.buttons_frame, text="Очистить", command=self.clear_form)
        self.clear_btn.pack(side=tk.LEFT, padx=5)
        
        # View applicants button
        self.view_btn = ttk.Button(self.buttons_frame, text="Показать заявления", command=self.view_applicants)
        self.view_btn.pack(side=tk.LEFT, padx=5)
    
    def create_form_fields(self):
        # Create form fields with labels
        fields = [
            ("ФИО", "last_name"),
            ("Имя", "first_name"),
            ("Отчество", "middle_name"),
            ("Дата рождения", "birth_date"),
            ("Паспорт", "passport"),
            ("СНИЛС", "snils"),
            ("Адрес", "address"),
            ("Телефон", "phone"),
            ("Email", "email"),
            ("Факультет", "faculty"),
            ("Направление", "direction"),
            ("Баллы ЕГЭ", "ege_scores"),
            ("Согласие на обработку ПД", "consent")
        ]
        
        self.fields = {}
        row = 0
        for label_text, field_key in fields:
            ttk.Label(self.form_tab, text=label_text + ":").grid(row=row, column=0, sticky=tk.W, pady=2)
            if field_key == "birth_date":
                entry = ttk.Entry(self.form_tab)
                entry.grid(row=row, column=1, sticky=tk.W, pady=2)
                self.fields[field_key] = entry
            elif field_key == "consent":
                var = tk.BooleanVar()
                chk = ttk.Checkbutton(self.form_tab, text="", variable=var)
                chk.grid(row=row, column=1, sticky=tk.W, pady=2)
                self.fields[field_key] = var
            else:
                entry = ttk.Entry(self.form_tab)
                entry.grid(row=row, column=1, sticky=tk.W, pady=2)
                self.fields[field_key] = entry
            row += 1
    
    def register_applicant(self):
        try:
            # Collect data from fields
            data = {}
            data['last_name'] = self.fields['last_name'].get().strip()
            data['first_name'] = self.fields['first_name'].get().strip()
            data['middle_name'] = self.fields['middle_name'].get().strip()
            data['birth_date'] = self.fields['birth_date'].get().strip()
            data['passport'] = self.fields['passport'].get().strip()
            data['snils'] = self.fields['snils'].get().strip()
            data['address'] = self.fields['address'].get().strip()
            data['phone'] = self.fields['phone'].get().strip()
            data['email'] = self.fields['email'].get().strip()
            data['faculty'] = self.fields['faculty'].get().strip()
            data['direction'] = self.fields['direction'].get().strip()
            data['ege_scores'] = self.fields['ege_scores'].get().strip()
            data['consent'] = self.fields['consent'].get() if isinstance(self.fields['consent'], bool) else bool(self.fields['consent'].get())
            
            # Validation
            if not data['last_name'] or not data['first_name']:
                messagebox.showerror("Ошибка", "ФИО обязательные поля")
                return
            
            if not data['consent']:
                messagebox.showerror("Ошибка", "Нужно дать согласие на обработку персональных данных")
                return
            
            # Save to database
            applicant_id = add_applicant(data)
            self.status_var.set(f"Заявление успешно сохранено. ID: {applicant_id}")
            messagebox.showinfo("Успех", f"Заявление №{applicant_id} сохранено")
            
            # Clear form
            self.clear_form()
            
        except Exception as e:
            self.status_var.set(f"Ошибка: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось сохранить заявление: {str(e)}")
    
    def clear_form(self):
        for key in self.fields:
            if isinstance(self.fields[key], tk.Entry):
                self.fields[key].delete(0, tk.END)
            elif isinstance(self.fields[key], tk.BooleanVar):
                self.fields[key].set(False)
        self.status_var.set("Форма очищена")
    
    def view_applicants(self):
        # New window to show applicants
        view_window = tk.Toplevel(self.root)
        view_window.title("Список заявлений")
        view_window.geometry("900x500")
        
        # Treeview for displaying applicants
        tree = ttk.Treeview(view_window, columns=("ID", "ФИО", "Факультет", "Направление", "Дата"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("ФИО", text="ФИО")
        tree.heading("Факультет", text="Факультет")
        tree.heading("Направление", text="Направление")
        tree.heading("Дата", text="Дата")
        
        tree.column("ID", width=50, anchor=tk.CENTER)
        tree.column("ФИО", width=150, anchor=tk.W)
        tree.column("Факультет", width=150, anchor=tk.W)
        tree.column("Направление", width=150, anchor=tk.W)
        tree.column("Дата", width=100, anchor=tk.CENTER)
        
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(view_window, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Load data
        conn = sqlite3.connect(database_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, last_name || " " || first_name || " " || middle_name as full_name, 
                   faculty, direction, created_at 
            FROM applicants 
            ORDER BY created_at DESC
        ''')
        rows = cursor.fetchall()
        conn.close()
        
        for row in rows:
            tree.insert("", tk.END, values=row)
        
        # Close button
        ttk.Button(view_window, text="Закрыть", command=view_window.destroy).pack(pady=5)

# Create main window
root = tk.Tk()
app = ApplicantApp(root)
root.mainloop()