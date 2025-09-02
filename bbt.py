from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler
import random
import threading
import time

TOKEN = '8289902233:AAHXOtnUVJkLHKg4VsblPiIgX1dhuiPoAww'

user_states = {}
SITES = ['HGZY', '1XBET', 'MCW', 'BAJI LIVE', 'Nagad88']

def generate_prediction(site_name):
    value = round(random.uniform(1.01, 12.9), 2)
    return f"Prediction for {site_name}: {value}x"

def start(update, context):
    keyboard = [[InlineKeyboardButton(site, callback_data=f'start_{site.replace(" ", "_")}')] for site in SITES]
    keyboard.append([InlineKeyboardButton("⏹ Stop All", callback_data='stop_all')])
    reply_markup = InlineKeyboardMarkup(keyboard)
    update.message.reply_text('Choose a site to start prediction:', reply_markup=reply_markup)

def prediction_loop(context, user_id, chat_id, site_key):
    user_state = user_states.setdefault(user_id, {})
    if not user_state.get(f'{site_key}_running', False):
        return

    def run():
        counter = user_state.get(f'{site_key}_counter', 0)
        while user_state.get(f'{site_key}_running', False):
            prediction = generate_prediction(site_key.replace('_', ' '))
            context.bot.send_message(chat_id=chat_id, text=prediction)
            counter += 1
            user_state[f'{site_key}_counter'] = counter
            if counter % 100 == 0:
                context.bot.send_message(chat_id=chat_id, text=f"🔥 Wow! 100 predictions done for {site_key.replace('_', ' ')}!")
            time.sleep(5)
        context.bot.send_message(chat_id=chat_id, text=f"⛔ Prediction stopped for {site_key.replace('_', ' ')}.")

    threading.Thread(target=run).start()

def button_handler(update, context):
    query = update.callback_query
    query.answer()
    user_id = update.effective_user.id
    user_state = user_states.setdefault(user_id, {})
    data = query.data

    if data.startswith('start_'):
        site_key = data.split('_', 1)[1]
        site_display = site_key.replace('_', ' ')
        if not user_state.get(f'{site_key}_running', False):
            user_state[f'{site_key}_running'] = True
            prediction_loop(context, user_id, query.message.chat_id, site_key)
            query.edit_message_text(f"▶️ Started prediction for {site_display}.")
        else:
            query.edit_message_text(f"⚠️ Prediction already running for {site_display}.")
    elif data == 'stop_all':
        for site in SITES:
            key = site.replace(' ', '_')
            user_state[f'{key}_running'] = False
        query.edit_message_text("✅ Stopped all predictions.")

def main():
    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler('start', start))
    dp.add_handler(CallbackQueryHandler(button_handler))

    print("🤖 Bot started with polling...")
    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()
