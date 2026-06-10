import pyodbc
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

# ===================== ПОДКЛЮЧЕНИЕ К БАЗЕ ДАННЫХ =====================
# Если нужно, замените SERVER на ваше имя экземпляра (например, localhost или (localdb)\\MSSQLLocalDB)
CONN_STR = (
    'DRIVER={ODBC Driver 17 for SQL Server};'
    'SERVER=localhost\\SQLEXPRESS;'
    'DATABASE=AcademyCoursesDB;'
    'Trusted_Connection=yes;'
)

def get_connection():
    return pyodbc.connect(CONN_STR)

# ===================== ГЛАВНОЕ ПРИЛОЖЕНИЕ =====================
class AcademyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Академия ДПО — Автоматизация учёта студентов")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)
        
        # Строка статуса (создаётся ПЕРВОЙ, чтобы все методы могли её использовать)
        self.status_var = tk.StringVar()
        self.status_var.set("Готово к работе")
        self.status_bar = ttk.Label(root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Верхняя панель с заголовком
        self.create_header()
        
        # Вкладки
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=(0,10))
        
        self.create_tab_courses()      # Курсы и группы
        self.create_tab_enroll()       # Запись слушателя
        self.create_tab_attendance()   # Посещаемость
        self.create_tab_grades()       # Успеваемость (оценки)
        self.create_tab_documents()    # Документы
        
        # Загружаем начальные данные
        self.refresh_courses_groups()
        self.load_students_groups()
        self.load_groups_for_attendance()
        self.load_groups_for_grades()
        self.refresh_documents()
    
    def create_header(self):
        """Верхняя панель с названием и датой"""
        header = tk.Frame(self.root, bg='#2c3e50', height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        title = tk.Label(header, text="📚 Система учёта слушателей ДПО",
                         font=('Segoe UI', 16, 'bold'), fg='white', bg='#2c3e50')
        title.pack(side=tk.LEFT, padx=20, pady=10)
        
        date_label = tk.Label(header, text=datetime.now().strftime("%d.%m.%Y"),
                              font=('Segoe UI', 10), fg='white', bg='#2c3e50')
        date_label.pack(side=tk.RIGHT, padx=20, pady=10)
    
    # ========== ВКЛАДКА 1: КУРСЫ И ГРУППЫ ==========
    def create_tab_courses(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="📖 Курсы и группы")
        
        # Блок курсов
        lbl_c = ttk.Label(tab, text="Список курсов", font=('Segoe UI', 10, 'bold'))
        lbl_c.pack(pady=(10,0))
        frame_c = ttk.Frame(tab)
        frame_c.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.tree_courses = ttk.Treeview(frame_c, columns=('ID','Название','Часов','Стоимость'), show='headings', height=6)
        self.tree_courses.heading('ID', text='ID')
        self.tree_courses.heading('Название', text='Название курса')
        self.tree_courses.heading('Часов', text='Акад. часов')
        self.tree_courses.heading('Стоимость', text='Стоимость (руб.)')
        self.tree_courses.column('ID', width=50)
        self.tree_courses.column('Название', width=350)
        self.tree_courses.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_c = ttk.Scrollbar(frame_c, orient=tk.VERTICAL, command=self.tree_courses.yview)
        scroll_c.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree_courses.configure(yscrollcommand=scroll_c.set)
        
        # Блок групп
        lbl_g = ttk.Label(tab, text="Сформированные группы", font=('Segoe UI', 10, 'bold'))
        lbl_g.pack(pady=(10,0))
        frame_g = ttk.Frame(tab)
        frame_g.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.tree_groups = ttk.Treeview(frame_g, columns=('ID','Название','Курс','Преподаватель','Начало','Конец','Мест'), show='headings', height=6)
        for col in ('ID','Название','Курс','Преподаватель','Начало','Конец','Мест'):
            self.tree_groups.heading(col, text=col)
        self.tree_groups.column('ID', width=50)
        self.tree_groups.column('Название', width=120)
        self.tree_groups.column('Курс', width=200)
        self.tree_groups.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_g = ttk.Scrollbar(frame_g, orient=tk.VERTICAL, command=self.tree_groups.yview)
        scroll_g.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree_groups.configure(yscrollcommand=scroll_g.set)
        
        btn_refresh = ttk.Button(tab, text="🔄 Обновить данные", command=self.refresh_courses_groups)
        btn_refresh.pack(pady=10)
    
    def refresh_courses_groups(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            for row in self.tree_courses.get_children():
                self.tree_courses.delete(row)
            for row in self.tree_groups.get_children():
                self.tree_groups.delete(row)
            cur.execute("SELECT ID_курса, Название, Продолжительность_часов, Стоимость FROM Курсы")
            for r in cur.fetchall():
                self.tree_courses.insert('', 'end', values=r)
            cur.execute("""
                SELECT Г.ID_группы, Г.Название_группы, К.Название, П.ФИО, 
                       Г.Дата_начала, Г.Дата_окончания, Г.Вместимость
                FROM Группы Г
                JOIN Курсы К ON Г.ID_курса = К.ID_курса
                JOIN Преподаватели П ON Г.ID_преподавателя = П.ID_преподавателя
            """)
            for r in cur.fetchall():
                self.tree_groups.insert('', 'end', values=r)
            conn.close()
            self.status_var.set(f"Данные обновлены: {len(self.tree_courses.get_children())} курсов, {len(self.tree_groups.get_children())} групп")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные:\n{e}")
            self.status_var.set("Ошибка загрузки")
    
    # ========== ВКЛАДКА 2: ЗАПИСЬ СЛУШАТЕЛЯ ==========
    def create_tab_enroll(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="✍️ Запись слушателя")
        
        main_frame = ttk.Frame(tab, padding=30)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="Выберите студента:", font=('Segoe UI', 10)).grid(row=0, column=0, sticky='e', pady=8, padx=5)
        self.student_combo = ttk.Combobox(main_frame, width=60, font=('Segoe UI', 9))
        self.student_combo.grid(row=0, column=1, pady=8, padx=5)
        
        ttk.Label(main_frame, text="Выберите группу:", font=('Segoe UI', 10)).grid(row=1, column=0, sticky='e', pady=8, padx=5)
        self.group_combo = ttk.Combobox(main_frame, width=60, font=('Segoe UI', 9))
        self.group_combo.grid(row=1, column=1, pady=8, padx=5)
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="✅ Записать на курс", command=self.enroll_student).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="🔄 Обновить списки", command=self.load_students_groups).pack(side=tk.LEFT, padx=10)
    
    def load_students_groups(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT ID_студента, Фамилия + ' ' + Имя + ' ' + ISNULL(Отчество, '') FROM Студенты")
            students = cur.fetchall()
            self.student_combo['values'] = [f"{s[1]} (ID:{s[0]})" for s in students]
            cur.execute("SELECT ID_группы, Название_группы FROM Группы")
            groups = cur.fetchall()
            self.group_combo['values'] = [f"{g[1]} (ID:{g[0]})" for g in groups]
            conn.close()
            self.status_var.set("Списки студентов и групп загружены")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить списки:\n{e}")
    
    def enroll_student(self):
        student_str = self.student_combo.get()
        group_str = self.group_combo.get()
        if not student_str or not group_str:
            messagebox.showwarning("Внимание", "Выберите студента и группу")
            return
        try:
            student_id = int(student_str.split('ID:')[1].rstrip(')'))
            group_id = int(group_str.split('ID:')[1].rstrip(')'))
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO Записи_на_курсы (ID_студента, ID_группы, Дата_записи, ID_статуса) VALUES (?, ?, GETDATE(), 1)", (student_id, group_id))
            conn.commit()
            conn.close()
            messagebox.showinfo("Успех", "Слушатель успешно записан на курс")
            self.status_var.set(f"Записан студент {student_str} в группу {group_str}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Запись не удалась:\n{e}")
    
    # ========== ВКЛАДКА 3: ПОСЕЩАЕМОСТЬ ==========
    def create_tab_attendance(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="📋 Посещаемость")
        
        # Панель управления
        control = ttk.Frame(tab, padding=10)
        control.pack(fill=tk.X)
        ttk.Label(control, text="Группа:").grid(row=0, column=0, padx=5)
        self.att_group_combo = ttk.Combobox(control, width=40)
        self.att_group_combo.grid(row=0, column=1, padx=5)
        self.att_group_combo.bind('<<ComboboxSelected>>', self.load_students_for_attendance)
        
        ttk.Label(control, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=2, padx=5)
        self.att_date_entry = ttk.Entry(control, width=12)
        self.att_date_entry.grid(row=0, column=3, padx=5)
        self.att_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Таблица студентов
        self.att_tree = ttk.Treeview(tab, columns=('ID','ФИО','Присутствие'), show='headings', height=12)
        self.att_tree.heading('ID', text='ID')
        self.att_tree.heading('ФИО', text='ФИО слушателя')
        self.att_tree.heading('Присутствие', text='Присутствие')
        self.att_tree.column('ID', width=50)
        self.att_tree.column('ФИО', width=400)
        self.att_tree.column('Присутствие', width=100)
        self.att_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Кнопка сохранения
        btn_save = ttk.Button(tab, text="💾 Сохранить посещаемость", command=self.save_attendance)
        btn_save.pack(pady=5)
        
        self.load_groups_for_attendance()
    
    def load_groups_for_attendance(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT ID_группы, Название_группы FROM Группы")
            groups = cur.fetchall()
            self.att_group_combo['values'] = [f"{g[1]} (ID:{g[0]})" for g in groups]
            conn.close()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
    
    def load_students_for_attendance(self, event=None):
        group_str = self.att_group_combo.get()
        if not group_str:
            return
        group_id = int(group_str.split('ID:')[1].rstrip(')'))
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT С.ID_студента, С.Фамилия + ' ' + С.Имя + ' ' + ISNULL(С.Отчество, '')
                FROM Записи_на_курсы З
                JOIN Студенты С ON З.ID_студента = С.ID_студента
                WHERE З.ID_группы = ? AND З.ID_статуса = 1
            """, (group_id,))
            students = cur.fetchall()
            conn.close()
            # очистить
            for row in self.att_tree.get_children():
                self.att_tree.delete(row)
            for s in students:
                self.att_tree.insert('', 'end', iid=s[0], values=(s[0], s[1], '□'), tags=('unchecked',))
            self.att_tree.tag_bind('unchecked', '<ButtonRelease-1>', self.toggle_check)
            self.status_var.set(f"Загружено {len(students)} слушателей")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
    
    def toggle_check(self, event):
        region = self.att_tree.identify_region(event.x, event.y)
        if region == 'cell':
            col = self.att_tree.identify_column(event.x)
            if col == '#3':
                item = self.att_tree.identify_row(event.y)
                cur_val = self.att_tree.item(item, 'values')[2]
                new_val = '✓' if cur_val == '□' else '□'
                vals = list(self.att_tree.item(item, 'values'))
                vals[2] = new_val
                self.att_tree.item(item, values=vals)
    
    def save_attendance(self):
        group_str = self.att_group_combo.get()
        date_str = self.att_date_entry.get().strip()
        if not group_str or not date_str:
            messagebox.showwarning("Внимание", "Выберите группу и дату")
            return
        group_id = int(group_str.split('ID:')[1].rstrip(')'))
        try:
            conn = get_connection()
            cur = conn.cursor()
            # Найти или создать занятие
            cur.execute("SELECT ID_занятия FROM Занятия WHERE ID_группы = ? AND Дата_занятия = ?", (group_id, date_str))
            row = cur.fetchone()
            if not row:
                cur.execute("INSERT INTO Занятия (ID_группы, Дата_занятия, Тема, Тип_занятия) VALUES (?, ?, 'Практика', 'практика')", (group_id, date_str))
                conn.commit()
                cur.execute("SELECT ID_занятия FROM Занятия WHERE ID_группы = ? AND Дата_занятия = ?", (group_id, date_str))
                lesson_id = cur.fetchone()[0]
            else:
                lesson_id = row[0]
            # Сохранить посещаемость
            for item in self.att_tree.get_children():
                vals = self.att_tree.item(item, 'values')
                student_id = vals[0]
                present = 1 if vals[2] == '✓' else 0
                cur.execute("SELECT 1 FROM Посещаемость WHERE ID_занятия = ? AND ID_студента = ?", (lesson_id, student_id))
                if cur.fetchone():
                    cur.execute("UPDATE Посещаемость SET Присутствие = ? WHERE ID_занятия = ? AND ID_студента = ?", (present, lesson_id, student_id))
                else:
                    cur.execute("INSERT INTO Посещаемость (ID_занятия, ID_студента, Присутствие) VALUES (?, ?, ?)", (lesson_id, student_id, present))
            conn.commit()
            conn.close()
            messagebox.showinfo("Успех", "Посещаемость сохранена")
            self.status_var.set("Посещаемость сохранена")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
    
    # ========== ВКЛАДКА 4: УСПЕВАЕМОСТЬ (ОЦЕНКИ) ==========
    def create_tab_grades(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="🎓 Успеваемость")
        
        main_frame = ttk.Frame(tab, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="Группа:").grid(row=0, column=0, sticky='e', pady=5, padx=5)
        self.grade_group_combo = ttk.Combobox(main_frame, width=50)
        self.grade_group_combo.grid(row=0, column=1, pady=5, padx=5)
        self.grade_group_combo.bind('<<ComboboxSelected>>', self.load_students_for_grades)
        
        ttk.Label(main_frame, text="Студент:").grid(row=1, column=0, sticky='e', pady=5, padx=5)
        self.grade_student_combo = ttk.Combobox(main_frame, width=50)
        self.grade_student_combo.grid(row=1, column=1, pady=5, padx=5)
        
        ttk.Label(main_frame, text="Тема / экзамен:").grid(row=2, column=0, sticky='e', pady=5, padx=5)
        self.grade_topic_entry = ttk.Entry(main_frame, width=50)
        self.grade_topic_entry.grid(row=2, column=1, pady=5, padx=5)
        
        ttk.Label(main_frame, text="Оценка:").grid(row=3, column=0, sticky='e', pady=5, padx=5)
        self.grade_value_combo = ttk.Combobox(main_frame, values=['отлично','хорошо','удовлетворительно','неудовлетворительно','зачтено','не зачтено'], width=20)
        self.grade_value_combo.grid(row=3, column=1, pady=5, padx=5, sticky='w')
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="💾 Сохранить оценку", command=self.save_grade).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="🔄 Обновить", command=self.load_groups_for_grades).pack(side=tk.LEFT, padx=10)
    
    def load_groups_for_grades(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT ID_группы, Название_группы FROM Группы")
            groups = cur.fetchall()
            self.grade_group_combo['values'] = [f"{g[1]} (ID:{g[0]})" for g in groups]
            conn.close()
            self.status_var.set("Список групп загружен")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
    
    def load_students_for_grades(self, event=None):
        group_str = self.grade_group_combo.get()
        if not group_str:
            return
        group_id = int(group_str.split('ID:')[1].rstrip(')'))
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT С.ID_студента, С.Фамилия + ' ' + С.Имя + ' ' + ISNULL(С.Отчество, '')
                FROM Записи_на_курсы З
                JOIN Студенты С ON З.ID_студента = С.ID_студента
                WHERE З.ID_группы = ? AND З.ID_статуса = 1
            """, (group_id,))
            students = cur.fetchall()
            conn.close()
            self.grade_student_combo['values'] = [f"{s[1]} (ID:{s[0]})" for s in students]
            self.status_var.set(f"Загружено {len(students)} слушателей")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
    
    def save_grade(self):
        group_str = self.grade_group_combo.get()
        student_str = self.grade_student_combo.get()
        topic = self.grade_topic_entry.get().strip()
        grade = self.grade_value_combo.get()
        if not group_str or not student_str or not topic or not grade:
            messagebox.showwarning("Внимание", "Заполните все поля")
            return
        group_id = int(group_str.split('ID:')[1].rstrip(')'))
        student_id = int(student_str.split('ID:')[1].rstrip(')'))
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO Успеваемость (ID_студента, ID_группы, Тема_аттестации, Оценка, Дата_аттестации)
                VALUES (?, ?, ?, ?, GETDATE())
            """, (student_id, group_id, topic, grade))
            conn.commit()
            conn.close()
            messagebox.showinfo("Успех", "Оценка сохранена")
            self.status_var.set(f"Оценка для {student_str} сохранена")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
    
    # ========== ВКЛАДКА 5: ДОКУМЕНТЫ ==========
    def create_tab_documents(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="📄 Документы")
        
        self.doc_tree = ttk.Treeview(tab, columns=('Номер','Студент','Курс','Дата выдачи','Тип'), show='headings', height=15)
        self.doc_tree.heading('Номер', text='Номер документа')
        self.doc_tree.heading('Студент', text='Слушатель')
        self.doc_tree.heading('Курс', text='Курс')
        self.doc_tree.heading('Дата выдачи', text='Дата выдачи')
        self.doc_tree.heading('Тип', text='Тип документа')
        self.doc_tree.column('Номер', width=120)
        self.doc_tree.column('Студент', width=250)
        self.doc_tree.column('Курс', width=250)
        self.doc_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        btn_refresh = ttk.Button(tab, text="🔄 Обновить список", command=self.refresh_documents)
        btn_refresh.pack(pady=5)
    
    def refresh_documents(self):
        try:
            for row in self.doc_tree.get_children():
                self.doc_tree.delete(row)
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT Д.Номер_документа, 
                       С.Фамилия + ' ' + С.Имя + ' ' + ISNULL(С.Отчество, ''),
                       К.Название,
                       Д.Дата_выдачи,
                       Д.Тип_документа
                FROM Документы Д
                JOIN Студенты С ON Д.ID_студента = С.ID_студента
                JOIN Курсы К ON Д.ID_курса = К.ID_курса
            """)
            for r in cur.fetchall():
                self.doc_tree.insert('', 'end', values=r)
            conn.close()
            self.status_var.set(f"Загружено {len(self.doc_tree.get_children())} документов")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

# ===================== ЗАПУСК =====================
if __name__ == "__main__":
    root = tk.Tk()
    app = AcademyApp(root)
    root.mainloop()