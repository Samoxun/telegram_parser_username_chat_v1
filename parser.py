import customtkinter as ctk
import asyncio
import json
import os
import sys
import importlib.util
import subprocess
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError, ApiIdInvalidError
from tabulate import tabulate
import webbrowser

CONFIG_FILE = 'config.json'
SESSION_FILE = 'session_name.session'

REQUIRED_MODULES = ['telethon', 'tabulate', 'customtkinter']

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")


def save_config(data):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(data, f)


def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {}


def check_dependencies():
    missing = []
    for module in REQUIRED_MODULES:
        if not importlib.util.find_spec(module):
            missing.append(module)
    return missing


class ParserApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Telegram Parser | Coder @Samoxun")
        self.geometry("550x630")
        self.resizable(False, False)

        self.missing_modules = check_dependencies()

        # GUI Elements
        self.label_notice = ctk.CTkLabel(self, text="⚠️ Убедитесь, что зависимости установлены", text_color="orange")
        self.install_button = ctk.CTkButton(self, text="Установить зависимости", command=self.install_dependencies)

        self.api_id = ctk.CTkEntry(self, placeholder_text="API ID")
        self.api_hash = ctk.CTkEntry(self, placeholder_text="API HASH")
        self.phone = ctk.CTkEntry(self, placeholder_text="Телефон с +")
        self.chat_id = ctk.CTkEntry(self, placeholder_text="Chat ID или @username")
        self.start_button = ctk.CTkButton(self, text="🚀 Запустить", command=self.start_parsing)

        self.logbox = ctk.CTkTextbox(self, height=250, state='disabled')

        self.link_label1 = ctk.CTkLabel(self, text="Канал | @Samoxun_coding_lolz", text_color="cyan", cursor="hand2")
        self.link_label2 = ctk.CTkLabel(self, text="Контакт | @Samoxun", text_color="cyan", cursor="hand2")

        # Layout
        self.label_notice.pack(pady=(10, 5))
        if self.missing_modules:
            self.install_button.pack(pady=(0, 10))

        self.api_id.pack(pady=8, padx=20, fill='x')
        self.api_hash.pack(pady=8, padx=20, fill='x')
        self.phone.pack(pady=8, padx=20, fill='x')
        self.chat_id.pack(pady=8, padx=20, fill='x')
        self.start_button.pack(pady=15)
        self.logbox.pack(pady=10, padx=20, fill='both', expand=True)
        self.link_label1.pack(pady=(8, 2))
        self.link_label2.pack()

        # Bind Links
        self.link_label1.bind("<Button-1>", lambda e: webbrowser.open("https://t.me/samoxun_coding_lolz"))
        self.link_label2.bind("<Button-1>", lambda e: webbrowser.open("https://t.me/Samoxun"))

        self.load_config()

    def install_dependencies(self):
        for module in self.missing_modules:
            self.log(f"📦 Устанавливаем: {module}")
            subprocess.check_call([sys.executable, "-m", "pip", "install", module])
        self.log("✅ Все зависимости установлены. Перезапустите программу.")
        self.install_button.configure(state="disabled")

    def load_config(self):
        config = load_config()
        self.api_id.insert(0, config.get('api_id', ''))
        self.api_hash.insert(0, config.get('api_hash', ''))
        self.phone.insert(0, config.get('phone', ''))
        self.chat_id.insert(0, config.get('chat_id', ''))

    def log(self, message):
        self.logbox.configure(state='normal')
        self.logbox.insert('end', message + '\n')
        self.logbox.see('end')
        self.logbox.configure(state='disabled')
        self.update()

    def ask_code(self):
        dialog = ctk.CTkInputDialog(title="🔐 Код подтверждения", text="Введите код из Telegram:")
        return dialog.get_input()

    def ask_password(self):
        dialog = ctk.CTkInputDialog(title="🔒 2FA пароль", text="Введите пароль от Telegram:")
        return dialog.get_input()

    def start_parsing(self):
        config = {
            'api_id': self.api_id.get(),
            'api_hash': self.api_hash.get(),
            'phone': self.phone.get(),
            'chat_id': self.chat_id.get()
        }
        save_config(config)
        asyncio.run(self.run_parser(config))

    async def run_parser(self, config):
        self.log("📡 Подключаемся к Telegram...")

        try:
            client = TelegramClient(SESSION_FILE, int(config['api_id']), config['api_hash'])
            await client.connect()

            if not await client.is_user_authorized():
                self.log("🔐 Авторизация...")
                await client.send_code_request(config['phone'])
                code = self.ask_code()

                try:
                    await client.sign_in(config['phone'], code)
                except SessionPasswordNeededError:
                    password = self.ask_password()
                    await client.sign_in(password=password)

            self.log("✅ Авторизация успешна!")

            chat = await client.get_entity(config['chat_id'])
            users_data = []

            self.log("🔍 Собираем участников...")

            async for user in client.iter_participants(chat):
                if user.bot:
                    continue
                name = user.first_name or "Без имени"
                username = user.username or None
                link = f"t.me/{username}" if username else "Нет ссылки"
                users_data.append([name, link])

            table = tabulate(users_data, headers=["Имя", "Ссылка"], tablefmt="grid")
            with open("users.txt", "w", encoding="utf-8") as f:
                f.write(table)

            self.log("📁 Готово! Сохранили в users.txt")

            await client.disconnect()

        except ApiIdInvalidError:
            self.log("❌ API ID / HASH неверные.")
        except Exception as e:
            self.log(f"❌ Ошибка: {e}")


if __name__ == '__main__':
    app = ParserApp()
    app.mainloop()
