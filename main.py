import telebot
import requests
from datetime import datetime
import sys
import io

# Исправление кодировки для Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


class CryptoTracker:
    """Класс для работы с API криптовалют"""
    
    def __init__(self):
        self.api_url = "https://api.coingecko.com/api/v3"
    
    def get_price(self, crypto_id):
        """Получить текущую цену криптовалюты"""
        try:
            url = f"{self.api_url}/simple/price"
            params = {
                'ids': crypto_id,
                'vs_currencies': 'usd',
                'include_24hr_change': 'true'
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if crypto_id in data:
                return data[crypto_id]
            return None
        except Exception as e:
            print(f"Ошибка при получении цены: {e}")
            return None
    
    def search_crypto(self, query):
        """Поиск криптовалюты по названию"""
        try:
            url = f"{self.api_url}/search"
            params = {'query': query}
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            coins = data.get('coins', [])[:5]  # Первые 5 результатов
            return coins
        except Exception as e:
            print(f"Ошибка при поиске: {e}")
            return []


class CryptoBot:
    """Основной класс Telegram бота"""
    
    def __init__(self, token):
        self.bot = telebot.TeleBot(token)
        self.tracker = CryptoTracker()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Настройка обработчиков команд"""
        
        @self.bot.message_handler(commands=['start'])
        def start_message(message):
            welcome_text = (
                "👋 Привет! Я бот для отслеживания криптовалют.\n\n"
                "Доступные команды:\n"
                "/price <название> - узнать цену криптовалюты\n"
                "/search <название> - найти криптовалюту\n"
                "/help - помощь\n\n"
                "Пример: /price bitcoin"
            )
            self.bot.reply_to(message, welcome_text)
        
        @self.bot.message_handler(commands=['help'])
        def help_message(message):
            help_text = (
                "📊 Как пользоваться ботом:\n\n"
                "1️⃣ /price bitcoin - получить цену Bitcoin\n"
                "2️⃣ /price ethereum - получить цену Ethereum\n"
                "3️⃣ /search dogecoin - найти Dogecoin\n\n"
                "Популярные криптовалюты:\n"
                "• bitcoin (BTC)\n"
                "• ethereum (ETH)\n"
                "• binancecoin (BNB)\n"
                "• cardano (ADA)\n"
                "• solana (SOL)"
            )
            self.bot.reply_to(message, help_text)
        
        @self.bot.message_handler(commands=['price'])
        def price_command(message):
            try:
                crypto_name = message.text.split(maxsplit=1)[1].lower()
                
                self.bot.reply_to(message, "⏳ Получаю данные...")
                
                price_data = self.tracker.get_price(crypto_name)
                
                if price_data:
                    price = price_data.get('usd', 0)
                    change_24h = price_data.get('usd_24h_change', 0)
                    
                    change_emoji = "📈" if change_24h > 0 else "📉"
                    change_sign = "+" if change_24h > 0 else ""
                    
                    response = (
                        f"💰 {crypto_name.upper()}\n\n"
                        f"Цена: ${price:,.2f}\n"
                        f"Изменение за 24ч: {change_emoji} {change_sign}{change_24h:.2f}%\n\n"
                        f"🕐 {datetime.now().strftime('%H:%M:%S')}"
                    )
                    self.bot.reply_to(message, response)
                else:
                    self.bot.reply_to(
                        message, 
                        f"❌ Криптовалюта '{crypto_name}' не найдена.\n"
                        f"Используйте /search для поиска."
                    )
            
            except IndexError:
                self.bot.reply_to(
                    message, 
                    "⚠️ Укажите название криптовалюты.\nПример: /price bitcoin"
                )
            except Exception as e:
                self.bot.reply_to(message, f"❌ Ошибка: {str(e)}")
        
        @self.bot.message_handler(commands=['search'])
        def search_command(message):
            try:
                query = message.text.split(maxsplit=1)[1]
                
                self.bot.reply_to(message, "🔍 Ищу...")
                
                results = self.tracker.search_crypto(query)
                
                if results:
                    response = "🔎 Найденные криптовалюты:\n\n"
                    for coin in results:
                        name = coin.get('name', 'N/A')
                        symbol = coin.get('symbol', 'N/A').upper()
                        coin_id = coin.get('id', 'N/A')
                        response += f"• {name} ({symbol})\n  ID: {coin_id}\n\n"
                    
                    response += "Используйте /price <ID> для получения цены"
                    self.bot.reply_to(message, response)
                else:
                    self.bot.reply_to(message, "❌ Ничего не найдено")
            
            except IndexError:
                self.bot.reply_to(
                    message, 
                    "⚠️ Укажите название для поиска.\nПример: /search bitcoin"
                )
            except Exception as e:
                self.bot.reply_to(message, f"❌ Ошибка: {str(e)}")
    
    def run(self):
        """Запуск бота"""
        print("Бот запущен...")
        self.bot.infinity_polling()


# Запуск бота
if __name__ == "__main__":
    # Замените на ваш токен от @BotFather
    BOT_TOKEN = "8350994858:AAGI_jI0G6_qS3WGBTcylbrDdFAyD5P0ixU"
    
    bot = CryptoBot(BOT_TOKEN)
    bot.run()