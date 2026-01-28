import telebot
from telebot import types
import random
import json
import os
from datetime import datetime, timedelta

TOKEN = ''
bot = telebot.TeleBot(TOKEN)

# --- ID СТИКЕРОВ ---
STICKER_HELLO = 'CAACAgQAAxkBAANRaXIUgYUuprvgLMf0TLxSSEkeODYAAr8RAAKm8XEerbGHklFUk2s4BA'
STICKER_FISH = 'CAACAgQAAxkBAANfaXIVjN_8ImRnxVFI6-sJV9YX-E0AAmYYAAJGfaFR42v_i1yIcgg4BA'
STICKER_STATUS = 'CAACAgQAAxkBAAN7aXIXwaoNrCW7R4tWDIUI2ih9sLYAAr4UAAJ2g6lRwiJSJsWgj704BA'
STICKER_BRUSH = 'CAACAgQAAxkBAANhaXIV7K49eS0q3F6ZKBOT3OiOxbgAAigLAAIOSOhQ09QM2yPR1Ok4BA'
STICKER_FOREST = 'CAACAgUAAxkBAAIFNmlydIoaRFHj-D3rVZWaYuJeJ_bOAALGCAACmRlQVRs914BauzJHOAQ'

DB_FILE = 'users_data.json'


def load_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}


def save_db(data):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


users = load_db()


def get_user(user_id, first_name, username=None):
    uid = str(user_id)
    if uid not in users:
        users[uid] = {
            'name': first_name,
            'username': username,
            'satiety': 50,
            'level': 1,
            'xp': 0,
            'murliki': 500,
            'items': [],
            'resources': {'🐟 Рыба': 2, '🧶 Шерсть': 0, '🧵 Нитки': 0},
            'last_fish_time': None,
            'last_forest_time': None,
            'last_brush_time': None,
            'last_chicken_time': None,
            'last_cow_time': None,
            'last_pig_time': None,
            'current_quest': None,
            'quest_progress': 0,
            'last_quest_time': None
        }
        save_db(users)
    return users[uid]


def generate_quest(level):
    """Генерирует случайный квест в зависимости от уровня игрока"""

    # Множители в зависимости от уровня
    difficulty_multiplier = 1 + (level - 1) * 0.3  # Сложность растет на 30% за уровень
    reward_multiplier = 1 + (level - 1) * 0.5  # Награда растет на 50% за уровень

    base_quests = [
        {"type": "fish", "base_target": 10, "text": "🎣 Поймай {target} рыб", "base_reward": 250, "base_xp": 500},
        {"type": "forest", "base_target": 3, "text": "🏡 Посети соседский двор {target} раз", "base_reward": 250,
         "base_xp": 500},
        {"type": "brush", "base_target": 2, "text": "🧶 Вычеши котика {target} раз", "base_reward": 250, "base_xp": 500},
        {"type": "craft_thread", "base_target": 5, "text": "🧵 Скрафти {target} Ниток", "base_reward": 250,
         "base_xp": 500},
        {"type": "feed", "base_target": 5, "text": "😋 Покорми котика {target} раз", "base_reward": 250, "base_xp": 500},
        {"type": "farm_chicken", "base_target": 3, "text": "🐥 Собери яйца {target} раз", "base_reward": 250,
         "base_xp": 500},
        {"type": "craft_bread", "base_target": 3, "text": "🍞 Испеки {target} хлеба", "base_reward": 250,
         "base_xp": 500},
        {"type": "fish_shrimp", "base_target": 20, "text": "🦐 Поймай {target} креветок", "base_reward": 250,
         "base_xp": 500}
    ]

    base_quest = random.choice(base_quests)

    # Рассчитываем финальные значения
    target = max(1, int(base_quest['base_target'] * difficulty_multiplier))
    reward = int(base_quest['base_reward'] * reward_multiplier)
    xp_reward = int(base_quest['base_xp'] * reward_multiplier)

    return {
        "type": base_quest['type'],
        "target": target,
        "text": base_quest['text'].format(target=target),
        "reward": reward,
        "xp_reward": xp_reward,
        "level": level
    }


# --- КЛАВИАТУРЫ ---
def main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add("🌊 Рыбалка", "🏡 Соседский двор")
    markup.add("🧶 Вычесать", "🛠 Крафтинг")
    markup.add("🚜 Ферма", "🐈 Мой котик")
    markup.add("🎯 Квесты")
    return markup


def crafting_categories_markup():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("⚒ Верстак", callback_data="cat_workbench"),
        types.InlineKeyboardButton("🧵 Ателье", callback_data="cat_atelier")
    )
    markup.add(types.InlineKeyboardButton("🍳 Кухня", callback_data="cat_kitchen"))
    return markup


def cat_menu_markup():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🧺 Корзина", callback_data="op_bsk"),
        types.InlineKeyboardButton("🎒 Рюкзак", callback_data="op_bpk")
    )
    markup.add(types.InlineKeyboardButton("😋 Покормить", callback_data="feed_cat"))
    return markup


def quest_markup(decline_cost=250):
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(types.InlineKeyboardButton(f"❌ Отклонить квест (-{decline_cost} 💰)", callback_data="decline_quest"))
    return markup


def check_quest_progress(user, quest_type, amount=1):
    """Проверяет и обновляет прогресс квеста"""
    if not user.get('current_quest'):
        return None

    quest = user['current_quest']
    if quest['type'] == quest_type:
        user['quest_progress'] += amount
        if user['quest_progress'] >= quest['target']:
            # Квест выполнен!
            user['murliki'] = user.get('murliki', 0) + quest['reward']
            user['xp'] = user.get('xp', 0) + quest['xp_reward']

            # Проверка повышения уровня
            level_up = False
            while user['xp'] >= 1000:
                user['xp'] -= 1000
                user['level'] = user.get('level', 1) + 1
                level_up = True

            user['current_quest'] = None
            user['quest_progress'] = 0
            save_db(users)

            return {
                'murliki': quest['reward'],
                'xp': quest['xp_reward'],
                'level_up': level_up,
                'new_level': user.get('level', 1) if level_up else None
            }
        save_db(users)
    return None


# --- ОБРАБОТКА /START ---
@bot.message_handler(commands=['start'])
def handle_start(message):
    user = get_user(message.from_user.id, message.from_user.first_name, message.from_user.username)
    bot.send_sticker(message.chat.id, STICKER_HELLO)
    bot.send_message(message.chat.id, "Мяу! Бот запущен.", reply_markup=main_keyboard())


# --- ОБРАБОТКА ТЕКСТА ---
@bot.message_handler(content_types=['text'])
def handle_text(message):
    user = get_user(message.from_user.id, message.from_user.first_name, message.from_user.username)
    now = datetime.now()
    res = user['resources']

    if message.text == "🌊 Рыбалка":
        if user['last_fish_time'] and now < datetime.fromisoformat(user['last_fish_time']) + timedelta(minutes=30):
            wait = (datetime.fromisoformat(user['last_fish_time']) + timedelta(minutes=30)) - now
            bot.send_message(message.chat.id, f"🛑 Рано! Жди {wait.seconds // 60} мин.")
            return
        bot.send_sticker(message.chat.id, STICKER_FISH)
        caught_items = []

        # Рыба (всегда)
        fish = random.randint(1, 4)
        res['🐟 Рыба'] = res.get('🐟 Рыба', 0) + fish
        caught_items.append(f"🐟 Рыба x{fish}")

        # Проверка квеста на рыбалку
        quest_complete = check_quest_progress(user, 'fish', fish)

        # Водоросль (100%)
        seaweed = random.randint(5, 15)
        res['🌿 Водоросль'] = res.get('🌿 Водоросль', 0) + seaweed
        caught_items.append(f"🌿 Водоросль x{seaweed}")

        # Креветки (50%)
        shrimp_caught = 0
        if random.random() < 0.5:
            shrimp = random.randint(10, 20)
            shrimp_caught = shrimp
            res['🦐 Креветка'] = res.get('🦐 Креветка', 0) + shrimp
            caught_items.append(f"🦐 Креветка x{shrimp}")

        # Рак (50%)
        if random.random() < 0.5:
            crayfish = random.randint(1, 5)
            res['🦞 Рак'] = res.get('🦞 Рак', 0) + crayfish
            caught_items.append(f"🦞 Рак x{crayfish}")

        # Краб (50%)
        if random.random() < 0.5:
            crab = random.randint(5, 15)
            res['🦀 Краб'] = res.get('🦀 Краб', 0) + crab
            caught_items.append(f"🦀 Краб x{crab}")

        # Ракушка (50%)
        if random.random() < 0.5:
            shell = random.randint(1, 5)
            res['🐚 Ракушка'] = res.get('🐚 Ракушка', 0) + shell
            caught_items.append(f"🐚 Ракушка x{shell}")

        # Коралл (50%)
        if random.random() < 0.5:
            coral = random.randint(1, 5)
            res['🪸 Коралл'] = res.get('🪸 Коралл', 0) + coral
            caught_items.append(f"🪸 Коралл x{coral}")

        user['last_fish_time'] = now.isoformat()

        # Проверка квеста на креветок
        if shrimp_caught > 0:
            quest_shrimp = check_quest_progress(user, 'fish_shrimp', shrimp_caught)
            if quest_shrimp:
                quest_complete = quest_shrimp

        save_db(users)
        msg = "🌊 **Улов:**\n" + "\n".join(caught_items)
        if quest_complete:
            msg += f"\n\n🎉 Квест выполнен!\n💰 +{quest_complete['murliki']} мурликов\n✨ +{quest_complete['xp']} опыта"
            if quest_complete['level_up']:
                msg += f"\n🎊 Уровень повышен до {quest_complete['new_level']}!"
        bot.send_message(message.chat.id, msg, parse_mode="Markdown")

    elif message.text == "🏡 Соседский двор":
        if user.get('last_forest_time') and now < datetime.fromisoformat(user['last_forest_time']) + timedelta(hours=1,
                                                                                                               minutes=30):
            wait = (datetime.fromisoformat(user['last_forest_time']) + timedelta(hours=1, minutes=30)) - now
            bot.send_message(message.chat.id, f"🛑 Жди {wait.seconds // 3600} ч. {(wait.seconds % 3600) // 60} мин.")
            return
        bot.send_sticker(message.chat.id, STICKER_FOREST)
        found = []

        # Проверяем наличие сумочки в рюкзаке
        has_bag = "👜 Сумочка" in user['items']
        multiplier = 5 if has_bag else 1

        def add(k, c):
            actual_count = c * multiplier
            res[k] = res.get(k, 0) + actual_count
            found.append(f"{k} x{actual_count}")

        add("🪨 Камень", random.randint(3, 5))
        add("🪵 Палка", random.randint(2, 4))
        add("☘️ Клевер", 10)
        add("🌰 Орешек", 5)
        add("🥜 Арахис", 2)
        add("🌾 Пшеница", 6)
        add("🥕 Морковь", random.randint(3, 6))
        if random.random() < 0.6:
            add("🍎 Яблоко", 3)
        user['last_forest_time'] = now.isoformat()

        # Проверка квеста
        quest_complete = check_quest_progress(user, 'forest')

        save_db(users)

        bag_bonus = " (👜 Бонус x5!)" if has_bag else ""
        msg = f"🏡 **Соседский двор:**{bag_bonus}\n" + "\n".join(found)
        if quest_complete:
            msg += f"\n\n🎉 Квест выполнен!\n💰 +{quest_complete['murliki']} мурликов\n✨ +{quest_complete['xp']} опыта"
            if quest_complete['level_up']:
                msg += f"\n🎊 Уровень повышен до {quest_complete['new_level']}!"
        bot.send_message(message.chat.id, msg, parse_mode="Markdown")

    elif message.text == "🛠 Крафтинг":
        bot.send_message(message.chat.id, "Выберите раздел:", reply_markup=crafting_categories_markup())

    elif message.text == "🚜 Ферма":
        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(
            types.InlineKeyboardButton("🐥 Цыпа (Яички 🥚)", callback_data="farm_chicken"),
            types.InlineKeyboardButton("🐄 Коровка (Молочко 🥛)", callback_data="farm_cow"),
            types.InlineKeyboardButton("🐖 Свинка (Бекон 🥓)", callback_data="farm_pig")
        )
        bot.send_message(message.chat.id, "🚜 **Ваша ферма**", reply_markup=markup, parse_mode="Markdown")

    elif message.text == "🧶 Вычесать":
        if user['last_brush_time'] and now < datetime.fromisoformat(user['last_brush_time']) + timedelta(hours=3):
            wait = (datetime.fromisoformat(user['last_brush_time']) + timedelta(hours=3)) - now
            bot.send_message(message.chat.id, f"🛑 Жди {wait.seconds // 3600} ч. {(wait.seconds % 3600) // 60} мин.")
            return
        bot.send_sticker(message.chat.id, STICKER_BRUSH)
        added = random.randint(3, 7)
        res['🧶 Шерсть'] = res.get('🧶 Шерсть', 0) + added
        user['satiety'] = max(0, user['satiety'] - 15)
        user['last_brush_time'] = now.isoformat()

        # Проверка квеста
        quest_complete = check_quest_progress(user, 'brush')

        save_db(users)
        msg = f"Собрано {added} 🧶!"
        if quest_complete:
            msg += f"\n\n🎉 Квест выполнен!\n💰 +{quest_complete['murliki']} мурликов\n✨ +{quest_complete['xp']} опыта"
            if quest_complete['level_up']:
                msg += f"\n🎊 Уровень повышен до {quest_complete['new_level']}!"
        bot.send_message(message.chat.id, msg)

    elif message.text == "🐈 Мой котик":
        bot.send_sticker(message.chat.id, STICKER_STATUS)
        status_text = (
            f"🐈 **{user['name']}**\n"
            f"🌟 Уровень: {user.get('level', 1)}\n"
            f"✨ Опыт: {user.get('xp', 0)} / 1000\n"
            f"🥩 Сытость: {user['satiety']}%\n"
            f"💰 Мурлики: {user.get('murliki', 0)}"
        )
        bot.send_message(message.chat.id, status_text, reply_markup=cat_menu_markup(), parse_mode="Markdown")

    elif message.text == "🎯 Квесты":
        now = datetime.now()

        # Проверяем, можно ли получить новый квест
        if not user.get('current_quest'):
            last_quest = user.get('last_quest_time')
            if last_quest:
                last_time = datetime.fromisoformat(last_quest)
                if now < last_time + timedelta(hours=2):
                    wait = (last_time + timedelta(hours=2)) - now
                    hours = wait.seconds // 3600
                    minutes = (wait.seconds % 3600) // 60
                    bot.send_message(message.chat.id, f"⏳ Новый квест будет доступен через {hours}ч {minutes}мин")
                    return

            # Генерируем новый квест в зависимости от уровня
            player_level = user.get('level', 1)
            quest = generate_quest(player_level)
            user['current_quest'] = quest
            user['quest_progress'] = 0
            user['last_quest_time'] = now.isoformat()
            save_db(users)

            decline_cost = quest['reward']  # Стоимость отклонения = награда за квест
            bot.send_message(message.chat.id,
                             f"🎯 **Новый квест (Уровень {player_level}):**\n\n{quest['text']}\n💰 Награда: {quest['reward']} мурликов\n✨ Опыт: {quest['xp_reward']}",
                             reply_markup=quest_markup(decline_cost),
                             parse_mode="Markdown")
        else:
            # Показываем текущий квест
            quest = user['current_quest']
            progress = user.get('quest_progress', 0)
            quest_level = quest.get('level', 1)
            decline_cost = quest['reward']
            bot.send_message(message.chat.id,
                             f"🎯 **Текущий квест (Уровень {quest_level}):**\n\n{quest['text']}\n📊 Прогресс: {progress}/{quest['target']}\n💰 Награда: {quest['reward']} мурликов\n✨ Опыт: {quest['xp_reward']}",
                             reply_markup=quest_markup(decline_cost),
                             parse_mode="Markdown")


# --- ОБРАБОТКА CALLBACK ---
@bot.callback_query_handler(func=lambda call: True)
def cb_handler(call):
    uid = str(call.from_user.id)
    user = users.get(uid)
    if not user:
        bot.answer_callback_query(call.id, "❌ Ошибка! Напишите /start")
        return
    res = user['resources']
    now = datetime.now()

    # Опыт за крафт
    craft_xp = {
        "c_sor": 100, "c_sho": 100, "c_glo": 100, "c_soup": 100,
        "c_thread": 50, "c_hook": 50, "c_rod": 150, "c_iron": 200,
        "c_ring": 10000, "c_comb": 10000, "c_bag": 10000,
        "c_kala": 5000, "c_kimono": 500, "c_jacket": 5000,
        "c_soc": 100, "c_scarf": 100, "c_tshirt": 100,
        "c_hat": 200, "c_dress": 200
    }

    # ОТКЛОНЕНИЕ КВЕСТА
    if call.data == "decline_quest":
        if user.get('current_quest'):
            decline_cost = user['current_quest'].get('reward', 250)  # Стоимость = награда
            if user.get('murliki', 0) >= decline_cost:
                user['murliki'] -= decline_cost
                user['current_quest'] = None
                user['quest_progress'] = 0
                save_db(users)
                bot.answer_callback_query(call.id, f"❌ Квест отклонён. -{decline_cost} 💰", show_alert=True)
                try:
                    bot.delete_message(call.message.chat.id, call.message.message_id)
                except:
                    pass
            else:
                bot.answer_callback_query(call.id, f"❌ Не хватает мурликов! Нужно {decline_cost} 💰", show_alert=True)
        else:
            bot.answer_callback_query(call.id, "❌ Нет активного квеста", show_alert=True)
        return

    # ФЕРМА
    if call.data.startswith("farm_"):
        animal_data = {
            "farm_chicken": ("last_chicken_time", 1, "🐥 Цыпа спит!", "🥚 Яйцо", 5, 20),
            "farm_cow": ("last_cow_time", 2, "🐄 Коровка гуляет!", "🥛 Молоко", 20, 50),
            "farm_pig": ("last_pig_time", 3, "🐖 Свинка отдыхает!", "🥓 Бекон", 10, 30)
        }
        key, hours, msg, res_name, r_min, r_max = animal_data[call.data]
        last = user.get(key)
        if last and now < datetime.fromisoformat(last) + timedelta(hours=hours):
            wait = (datetime.fromisoformat(last) + timedelta(hours=hours)) - now
            bot.answer_callback_query(call.id, f"{msg} {wait.seconds // 3600}ч {(wait.seconds % 3600) // 60}мин",
                                      show_alert=True)
            return
        count = random.randint(r_min, r_max)
        res[res_name] = res.get(res_name, 0) + count
        user[key] = now.isoformat()

        # Проверка квеста на ферму
        quest_complete = check_quest_progress(user, call.data)

        save_db(users)
        response = f"✅ Собрано: {count} {res_name}!"
        if quest_complete:
            response += f"\n🎉 Квест выполнен!\n💰 +{quest_complete['murliki']}\n✨ +{quest_complete['xp']}"
            if quest_complete['level_up']:
                response += f"\n🎊 Уровень {quest_complete['new_level']}!"
        bot.answer_callback_query(call.id, response, show_alert=True)

    # МЕНЮ КРАФТА
    elif call.data == "cat_workbench":
        markup = types.InlineKeyboardMarkup(row_width=2)
        btns = [
            ("🧵 Нитки", "c_thread"), ("🪝 Крюк", "c_hook"),
            ("🎣 Удочка", "c_rod"), ("🍲 Суп", "c_soup"),
            ("🗿 Железо", "c_iron"), ("💍 Кольцо", "c_ring"),
            ("🪮 Расческа", "c_comb")
        ]
        for t, d in btns:
            markup.add(types.InlineKeyboardButton(t, callback_data=d))
        markup.add(types.InlineKeyboardButton("⬅️ Назад", callback_data="back_to_craft"))
        try:
            bot.edit_message_text("⚒ **Верстак**", call.message.chat.id, call.message.message_id, reply_markup=markup,
                                  parse_mode="Markdown")
        except:
            pass
        bot.answer_callback_query(call.id)

    elif call.data == "cat_atelier":
        markup = types.InlineKeyboardMarkup(row_width=2)
        btns = [
            ("🧤 Рукавички", "c_glo"), ("🧣 Шарфик", "c_scarf"),
            ("👘 Кимоно", "c_kimono"), ("👗 Платье", "c_dress"),
            ("🧥 Пальто", "c_coat"), ("👕 Футболка", "c_tshirt"),
            ("🥼 Пиджачок", "c_jacket"), ("👔 Рубашка", "c_shirt"),
            ("👖 Джинсы", "c_jeans"), ("👚 Сорочка", "c_sor"),
            ("🩳 Шорты", "c_sho"), ("🥻 Каларева", "c_kala"),
            ("🧦 Носочки", "c_soc"), ("👒 Шляпка", "c_hat"),
            ("👜 Сумочка", "c_bag")
        ]
        for t, d in btns:
            markup.add(types.InlineKeyboardButton(t, callback_data=d))
        markup.add(types.InlineKeyboardButton("⬅️ Назад", callback_data="back_to_craft"))
        try:
            bot.edit_message_text("🧵 **Ателье**", call.message.chat.id, call.message.message_id, reply_markup=markup,
                                  parse_mode="Markdown")
        except:
            pass
        bot.answer_callback_query(call.id)

    elif call.data == "cat_kitchen":
        markup = types.InlineKeyboardMarkup(row_width=2)
        btns = [
            ("🥣 Мука", "c_flour"), ("🧆 Барашки", "c_goat"),
            ("🧈 Масло", "c_butter"), ("🍞 Хлеб", "c_bread"),
            ("🍚 Творог", "c_tvorog"), ("🥖 Багет", "c_baguette"),
            ("🥞 Блинчики", "c_pancake"), ("🍳 Яичница", "c_eggs"),
            ("🧀 Сыр", "c_cheese"), ("🥯 Пончик", "c_donut"),
            ("🥧 Шарлотка", "c_charlotte"), ("🥪 Бутер", "c_sandw"),
            ("☕️ Кофе", "c_coffee"), ("🥟 Пельмень", "c_pelmen"),
            ("🍛 Тайка Мотайка", "c_thai"), ("🍤 Жареная креветка", "c_fried_shrimp")
        ]
        for t, d in btns:
            markup.add(types.InlineKeyboardButton(t, callback_data=d))
        markup.add(types.InlineKeyboardButton("⬅️ Назад", callback_data="back_to_craft"))
        try:
            bot.edit_message_text("🍳 **Кухня**\nГотовь вкусняшки из продуктов фермы!", call.message.chat.id,
                                  call.message.message_id, reply_markup=markup, parse_mode="Markdown")
        except:
            pass
        bot.answer_callback_query(call.id)

    elif call.data == "back_to_craft":
        try:
            bot.edit_message_text("Выберите раздел:", call.message.chat.id, call.message.message_id,
                                  reply_markup=crafting_categories_markup())
        except:
            pass
        bot.answer_callback_query(call.id)

    # --- РЕЦЕПТЫ ---
    recipes = {
        # Верстак
        "c_thread": ({"🧶 Шерсть": 5}, "🧵 Нитки", True),
        "c_hook": ({"🪨 Камень": 3}, "🪝 Крюк", True),
        "c_rod": ({"🪝 Крюк": 1, "🪵 Палка": 3}, "🎣 Удочка", False),
        "c_iron": ({"🪨 Камень": 10}, "🗿 Железо", True),
        "c_soup": ({"🍄‍🟫 Белый гриб": 2, "🍄 Мухоморчик": 2}, "🍲 Суп", True),
        "c_comb": ({"🗿 Железо": 100}, "🪮 Расческа", False),
        "c_ring": ({"🗿 Железо": 50}, "💍 Кольцо", False),

        # Ателье
        "c_glo": ({"🧵 Нитки": 5}, "🧤 Рукавички", False),
        "c_scarf": ({"🧵 Нитки": 10}, "🧣 Шарфик", False),
        "c_kimono": ({"🧵 Нитки": 50}, "👘 Кимоно", False),
        "c_dress": ({"🧵 Нитки": 20}, "👗 Платье", False),
        "c_coat": ({"🧵 Нитки": 100}, "🧥 Пальто", False),
        "c_tshirt": ({"🧵 Нитки": 10}, "👕 Футболка", False),
        "c_jacket": ({"🧵 Нитки": 200}, "🥼 Пиджачок", False),
        "c_shirt": ({"🧵 Нитки": 20}, "👔 Рубашка", False),
        "c_jeans": ({"🧵 Нитки": 20}, "👖 Джинсы", False),
        "c_sor": ({"🧵 Нитки": 5}, "👚 Сорочка", False),
        "c_sho": ({"🧵 Нитки": 5}, "🩳 Шорты", False),
        "c_kala": ({"🧵 Нитки": 200}, "🥻 Каларева", False),
        "c_soc": ({"🧵 Нитки": 10}, "🧦 Носочки", False),
        "c_hat": ({"🧵 Нитки": 20}, "👒 Шляпка", False),
        "c_bag": ({"🧵 Нитки": 500}, "👜 Сумочка", False),

        # Кухня
        "c_flour": ({"🌾 Пшеница": 3}, "🥣 Мука", True),
        "c_goat": ({"🌰 Орешек": 5, "🥜 Арахис": 5}, "🧆 Барашки", True),
        "c_butter": ({"🥛 Молоко": 2}, "🧈 Масло", True),
        "c_bread": ({"🥣 Мука": 2, "🥚 Яйцо": 1, "🥛 Молоко": 1}, "🍞 Хлеб", True),
        "c_tvorog": ({"🥛 Молоко": 4}, "🍚 Творог", True),
        "c_baguette": ({"🥣 Мука": 1, "🥚 Яйцо": 1, "🥛 Молоко": 1}, "🥖 Багет", True),
        "c_pancake": ({"🧈 Масло": 1, "🥣 Мука": 1, "🥚 Яйцо": 2}, "🥞 Блинчики", True),
        "c_eggs": ({"🥚 Яйцо": 5}, "🍳 Яичница", True),
        "c_cheese": ({"🧈 Масло": 1, "🍚 Творог": 2}, "🧀 Сыр", True),
        "c_donut": ({"🍚 Творог": 2, "🥣 Мука": 3, "🥚 Яйцо": 3}, "🥯 Пончик", True),
        "c_charlotte": ({"🍎 Яблоко": 5, "🥚 Яйцо": 3, "🥣 Мука": 2, "🥛 Молоко": 1}, "🥧 Шарлотка", True),
        "c_sandw": ({"🥓 Бекон": 3, "🍞 Хлеб": 2, "🧀 Сыр": 1}, "🥪 Бутер", True),
        "c_coffee": ({"🥜 Арахис": 3, "🌰 Орешек": 1}, "☕️ Кофе", True),
        "c_pelmen": ({"🥓 Бекон": 4, "🥣 Мука": 2, "🥚 Яйцо": 1}, "🥟 Пельмень", True),
        "c_thai": ({"🦐 Креветка": 2, "🦞 Рак": 1, "🦀 Краб": 1, "🥕 Морковь": 2, "🌾 Пшеница": 2}, "🍛 Тайка Мотайка", True),
        "c_fried_shrimp": ({"🦐 Креветка": 1, "🧈 Масло": 3}, "🍤 Жареная креветка", True)
    }

    if call.data in recipes:
        req, out, is_res = recipes[call.data]

        # Проверяем все недостающие ресурсы
        missing = []
        for it, count in req.items():
            have = res.get(it, 0)
            if have < count:
                need = count - have
                missing.append(f"{it} x{need}")

        if missing:
            msg = "❌ Не хватает: " + ", ".join(missing)
            bot.answer_callback_query(call.id, msg, show_alert=True)
            return

        for it, count in req.items():
            res[it] -= count
        if is_res:
            res[out] = res.get(out, 0) + 1
        else:
            user['items'].append(out)

        # Начисление опыта
        xp_gain = craft_xp.get(call.data, 0)
        user['xp'] += xp_gain

        # Проверка повышения уровня
        level_up_msg = ""
        while user['xp'] >= 1000:
            user['xp'] -= 1000
            user['level'] += 1
            level_up_msg = f"\n🎉 Уровень повышен! Теперь {user['level']} lvl!"

        # Проверка квеста на крафт
        quest_complete = None
        if call.data == "c_thread":
            quest_complete = check_quest_progress(user, 'craft_thread')
        elif call.data == "c_bread":
            quest_complete = check_quest_progress(user, 'craft_bread')

        save_db(users)

        msg = f"✅ Создано: {out}"
        if xp_gain > 0:
            msg += f"\n✨ +{xp_gain} опыта"
        msg += level_up_msg
        if quest_complete:
            msg += f"\n🎉 Квест выполнен!\n💰 +{quest_complete['murliki']}\n✨ +{quest_complete['xp']}"
            if quest_complete['level_up']:
                msg += f"\n🎊 Уровень {quest_complete['new_level']}!"

        bot.answer_callback_query(call.id, msg, show_alert=True)

    # КОРЗИНА И РЮКЗАК
    elif call.data == "op_bsk":
        t = "\n".join([f"{k}: {v}" for k, v in res.items() if v > 0])
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("⬅️ Назад", callback_data="to_p"))
        try:
            bot.edit_message_text(f"🧺 **КОРЗИНА:**\n\n{t or 'Пусто'}", call.message.chat.id, call.message.message_id,
                                  reply_markup=markup, parse_mode="Markdown")
        except:
            pass
        bot.answer_callback_query(call.id)

    elif call.data == "op_bpk":
        items_text = "\n".join(user['items']) if user['items'] else "Пусто"
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("⬅️ Назад", callback_data="to_p"))
        try:
            bot.edit_message_text(f"🎒 **РЮКЗАК:**\n\n{items_text}", call.message.chat.id, call.message.message_id,
                                  reply_markup=markup, parse_mode="Markdown")
        except:
            pass
        bot.answer_callback_query(call.id)

    elif call.data == "feed_cat":
        # Простая система кормления рыбой
        if res.get('🐟 Рыба', 0) >= 1:
            res['🐟 Рыба'] -= 1
            user['satiety'] = min(100, user['satiety'] + 20)

            # Проверка квеста на кормление
            quest_complete = check_quest_progress(user, 'feed')

            save_db(users)

            # Обновляем сообщение с новой сытостью
            status_text = (
                f"🐈 **{user['name']}**\n"
                f"🌟 Уровень: {user.get('level', 1)}\n"
                f"✨ Опыт: {user.get('xp', 0)} / 1000\n"
                f"🥩 Сытость: {user['satiety']}%\n"
                f"💰 Мурлики: {user.get('murliki', 0)}"
            )
            try:
                bot.edit_message_text(status_text, call.message.chat.id, call.message.message_id,
                                      reply_markup=cat_menu_markup(), parse_mode="Markdown")
            except:
                pass

            response = "😋 Ням-ням!"
            if quest_complete:
                response += f"\n🎉 Квест выполнен!\n💰 +{quest_complete['murliki']}\n✨ +{quest_complete['xp']}"
                if quest_complete['level_up']:
                    response += f"\n🎊 Уровень {quest_complete['new_level']}!"
            bot.answer_callback_query(call.id, response, show_alert=True)
        else:
            bot.answer_callback_query(call.id, "❌ Нет рыбы для кормления!", show_alert=True)

    elif call.data == "to_p":
        status_text = (
            f"🐈 **{user['name']}**\n"
            f"🌟 Уровень: {user.get('level', 1)}\n"
            f"✨ Опыт: {user.get('xp', 0)} / 1000\n"
            f"🥩 Сытость: {user['satiety']}%\n"
            f"💰 Мурлики: {user.get('murliki', 0)}"
        )
        try:
            bot.edit_message_text(status_text, call.message.chat.id, call.message.message_id,
                                  reply_markup=cat_menu_markup(), parse_mode="Markdown")
        except:
            pass
        bot.answer_callback_query(call.id)


if __name__ == '__main__':
    print("Бот запущен!")
    bot.polling(none_stop=True)