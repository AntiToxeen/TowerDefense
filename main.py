from config import TOKEN
import telebot
from telebot.types import Message, InlineKeyboardMarkup as ikm, InlineKeyboardButton as ikb, CallbackQuery
from database import *
import random
import time


class TowerBot:
    def __init__(self, token: str):
        self.bot = telebot.TeleBot(token)
        self.register_handlers()

    def register_handlers(self):
        @self.bot.message_handler(commands=["start"])
        def start(m: Message):
            if check_user(m.chat.id):
                user_data = read_user(m.chat.id)
                message = (f"Ты уже в игре! 🏰\n\nТвои характеристики:\n💖 Здоровье башни: {user_data[1]}\n"
                           f"⚔️ Урон стражников: {user_data[2]}\n")

                self.bot.send_message(m.chat.id, message)
            else:
                write_user([m.chat.id, 100, 10])
                welcome_message = "Добро пожаловать в игру TowerDefense! 🏰\n\n"
                welcome_message += "Твоя задача - защищать свою башню от врагов.\n"
                welcome_message += "Используй кнопки ниже для улучшения защиты!\n\n"
                welcome_message += "Твои стартовые характеристики:\n"
                welcome_message += "💖 Здоровье стен: 100\n"
                welcome_message += "⚔️ Урон стражников: 10\n"
                self.bot.send_message(m.chat.id, welcome_message)
            fight(m)

        @self.bot.message_handler(func=lambda m: m.text and m.text.lower() == "fight")
        def fight(m: Message):
            tower = read_user(m.chat.id)
            monster_damage = random.randint(20, 50) - tower[2]
            if monster_damage <= 0:
                pass
            else:
                tower[1] -= monster_damage
                write_user(tower)
            if tower[1] <= 0:
                self.bot.send_message(m.chat.id, "Башня разрушена… Game over.")
                delete_user(m.chat.id)
                time.sleep(2)
                start(m)
                return

            self.bot.send_message(
                m.chat.id,
                f"Монстры атаковали и нанесли {monster_damage} урона.\n"
                f"HP башни теперь: {tower.hp}.\nЧто делаем дальше?",
                reply_markup=self._upgrade_keyboard()
            )

        @self.bot.callback_query_handler(func=lambda call: True)
        def upgrade(call: CallbackQuery):
            tower = read_user(call.message.chat.id)
            if call.data == "wall":
                tower[1] += 20
                write_user(tower)
                text = f"Стены укреплены! HP теперь {tower[1]}."
            elif call.data == "guard":
                tower[2] += 5
                write_user(tower)
                text = f"Стражники наняты! Урон теперь {tower[2]}."
            else:
                text = "Неизвестное действие."

            self.bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=text + '\n\nнапиши fight чтобы продолжить сражение',
                reply_markup=None
            )

        @self.bot.message_handler(content_types=['text'])
        def txt_handler(m: Message):
            self.bot.reply_to(m, "Неизвестная команда")

    def run(self):
        self.bot.infinity_polling()

    @staticmethod
    def _upgrade_keyboard():
        kb = ikm()
        kb.row(
            ikb("Укрепить стены (+HP)", callback_data="wall"),
            ikb("Нанять стражников (+DMG)", callback_data="guard"))
        return kb


if __name__ == '__main__':
    app = TowerBot(TOKEN)
    app.run()
