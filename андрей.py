import threading
from socket import *
from customtkinter import *


class LoginWindow(CTk):
    def __init__(self):
        super().__init__()
        self.title("Вхід у чат")
        self.geometry("300x150")
        self.resizable(False, False)
        self.username = None

        set_appearance_mode("light")
        set_default_color_theme("blue")

        self.label = CTkLabel(self, text="Введіть ім'я користувача:")
        self.label.pack(pady=10)

        self.entry = CTkEntry(self, placeholder_text="Ваше ім'я")
        self.entry.pack(pady=5)
        self.entry.bind("<Return>", self.submit)

        self.button = CTkButton(self, text="Увійти", command=self.submit)
        self.button.pack(pady=10)

    def submit(self, event=None):
        name = self.entry.get().strip()
        if name:
            self.username = name
            self.destroy()  # Закрити вікно входу


class MainWindow(CTk):
    def __init__(self, username):
        super().__init__()

        # === Налаштування теми ===
        set_appearance_mode("light")
        set_default_color_theme("blue")

        self.geometry('400x300')
        self.username = username
        self.label = None
        self.entry = None
        self.change_name_button = None
        self.theme_switch = None
        self.emoji_frame = None

        # === Меню ===
        self.menu_frame = CTkFrame(self, width=30, height=300)
        self.menu_frame.pack_propagate(False)
        self.menu_frame.place(x=0, y=0)
        self.is_show_menu = False
        self.speed_animate_menu = -5
        self.btn = CTkButton(self, text='▶️', command=self.toggle_show_menu, width=30)
        self.btn.place(x=0, y=0)

        # === Основна частина ===
        self.chat_field = CTkTextbox(self, font=('Arial', 14, 'bold'), state='disable')
        self.chat_field.place(x=0, y=0)

        self.message_entry = CTkEntry(self, placeholder_text='Введіть повідомлення:', height=40)
        self.message_entry.place(x=0, y=0)
        self.message_entry.bind("<Return>", self.send_message_event)

        self.send_button = CTkButton(self, text='>', width=50, height=40, command=self.send_message)
        self.send_button.place(x=0, y=0)

        self.emoji_button = CTkButton(self, text='😊', width=40, height=40, command=self.toggle_emoji_frame)
        self.emoji_button.place(x=0, y=0)

        # === Зʼєднання з сервером ===
        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(('localhost', 8080))
            hello = f"TEXT@{self.username}@[SYSTEM] {self.username} приєднався(лась) до чату!\n"
            self.sock.send(hello.encode('utf-8'))
            threading.Thread(target=self.recv_message, daemon=True).start()
        except Exception as e:
            self.add_message(f"Не вдалося підключитися до сервера: {e}")

        self.adaptive_ui()

    # === Меню ===
    def toggle_show_menu(self):
        self.is_show_menu = not self.is_show_menu
        self.speed_animate_menu *= -1
        self.btn.configure(text='◀️' if self.is_show_menu else '▶️')
        self.show_menu()

        if self.is_show_menu and not self.label:
            self.label = CTkLabel(self.menu_frame, text='Імʼя')
            self.label.pack(pady=30)

            self.entry = CTkEntry(self.menu_frame)
            self.entry.insert(0, self.username)
            self.entry.pack()

            self.change_name_button = CTkButton(self.menu_frame, text="Змінити ім'я", command=self.change_username)
            self.change_name_button.pack(pady=10)

            self.theme_switch = CTkSwitch(self.menu_frame, text="Світла тема", command=self.toggle_theme)
            self.theme_switch.pack(pady=20)
            self.theme_switch.select()

    def show_menu(self):
        self.menu_frame.configure(width=self.menu_frame.winfo_width() + self.speed_animate_menu)
        if not self.menu_frame.winfo_width() >= 200 and self.is_show_menu:
            self.after(10, self.show_menu)
        elif self.menu_frame.winfo_width() >= 40 and not self.is_show_menu:
            self.after(10, self.show_menu)
            for widget in [self.label, self.entry, self.change_name_button, getattr(self, "theme_switch", None)]:
                if widget:
                    widget.destroy()
            self.label = None
            self.entry = None
            self.change_name_button = None
            self.theme_switch = None

    # === Адаптація інтерфейсу ===
    def adaptive_ui(self):
        self.menu_frame.configure(height=self.winfo_height())
        self.chat_field.place(x=self.menu_frame.winfo_width())
        self.chat_field.configure(width=self.winfo_width() - self.menu_frame.winfo_width(),
                                  height=self.winfo_height() - 40)
        self.send_button.place(x=self.winfo_width() - 50, y=self.winfo_height() - 40)
        self.emoji_button.place(x=self.winfo_width() - 90, y=self.winfo_height() - 40)
        self.message_entry.place(x=self.menu_frame.winfo_width(), y=self.send_button.winfo_y())
        self.message_entry.configure(
            width=self.winfo_width() - self.menu_frame.winfo_width() - self.send_button.winfo_width() - 40)
        self.after(50, self.adaptive_ui)

    # === Емодзі ===
    def toggle_emoji_frame(self):
        if self.emoji_frame and self.emoji_frame.winfo_exists():
            self.emoji_frame.destroy()
            self.emoji_frame = None
            return

        self.emoji_frame = CTkFrame(self, width=220, height=100, corner_radius=10)
        x = self.emoji_button.winfo_x() - 130
        y = self.emoji_button.winfo_y() - 100
        self.emoji_frame.place(x=x, y=y)

        emojis = ['🤣', '👍', '🥲', '😍', '💀','😎', '😶', '🤩', '😁']
        for i, em in enumerate(emojis):
            btn = CTkButton(self.emoji_frame, text=em, width=30, height=30,
                            command=lambda e=em: self.insert_emoji(e))
            btn.grid(row=i // 5, column=i % 5, padx=5, pady=5)

    def insert_emoji(self, emoji):
        self.message_entry.insert("end", emoji)
        if self.emoji_frame:
            self.emoji_frame.destroy()
            self.emoji_frame = None

    # === Повідомлення ===
    def add_message(self, text, is_own=False):
        self.chat_field.configure(state='normal')
        if is_own:
            self.chat_field.insert('end', f"Я: {text}\n")
        else:
            self.chat_field.insert('end', f"{text}\n")
        self.chat_field.see('end')
        self.chat_field.configure(state='disable')

    def send_message(self):
        message = self.message_entry.get()
        if message:
            self.add_message(f"{self.username}: {message}", is_own=True)
            data = f"TEXT@{self.username}@{message}\n"
            try:
                self.sock.sendall(data.encode())
            except:
                pass
        self.message_entry.delete(0, 'end')

    def send_message_event(self, event):
        self.send_message()

    def recv_message(self):
        buffer = ""
        try:
            while True:
                chunk = self.sock.recv(4096)
                if not chunk:
                    self.add_message("[Сервер розірвав з'єднання]")
                    break
                buffer += chunk.decode()
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
        except Exception as e:
            self.add_message(f"[Помилка з'єднання: {e}]")
        finally:
            self.sock.close()

    def handle_line(self, line):
        if not line:
            return
        parts = line.split("@", 3)
        msg_type = parts[0]

        if msg_type == "TEXT":
            if len(parts) >= 3:
                author = parts[1]
                message = parts[2]
                self.add_message(f"{author}: {message}")
        elif msg_type == "IMAGE":
            if len(parts) >= 4:
                author = parts[1]
                filename = parts[2]
                self.add_message(f"{author} надіслав(ла) зображення: {filename}")
        else:
            self.add_message(line)

    def change_username(self):
        new_name = self.entry.get().strip()
        if new_name and new_name != self.username:
            old_name = self.username
            self.username = new_name
            system_message = f"TEXT@{self.username}@[SYSTEM] {old_name} змінив(ла) імʼя на {self.username}\n"
            try:
                self.sock.send(system_message.encode())
            except Exception as e:
                self.add_message(f"[Не вдалося надіслати повідомлення: {e}]")

    def toggle_theme(self):
        if self.theme_switch.get() == 1:
            set_appearance_mode("dark")
            self.theme_switch.configure(text="Темна тема")
        else:
            set_appearance_mode("light")
            self.theme_switch.configure(text="Світла тема")


# === Запуск ===
if __name__ == "__main__":
    login = LoginWindow()
    login.mainloop()

    if login.username:  # якщо введено ім’я
        win = MainWindow(login.username)
        win.mainloop()
