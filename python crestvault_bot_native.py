"""
CrestVault Growth Bot - Python 3.14 Native Version
Uses only requests library, no python-telegram-bot dependency
"""

import os
import sys
import logging
import sqlite3
import random
import string
import json
import time
import threading
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List, Tuple

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Install requests if not available
try:
    import requests
    print("✅ Requests library found")
except ImportError:
    print("📦 Installing requests library...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
    import requests
    print("✅ Requests installed")

# ==================== CONFIGURATION ====================

# REPLACE WITH YOUR BOT TOKEN FROM @BOTFATHER
BOT_TOKEN = "8651944666:AAGiFHiWllCTbsMzPZyQB67Mfn8cKPWRCjo"  # Your token

# REPLACE WITH YOUR TELEGRAM USER ID (get from @userinfobot)
ADMIN_IDS = [7086011325]  # Your admin ID

# Company details
COMPANY_NAME = "CrestVault Growth"
WEBSITE_URL = "https://crestvaultgrowth.online"
SUPPORT_EMAIL = "support@crestvaultgrowth.online"
SUPPORT_USERNAME = "@CrestVaultSupport"

# Bot username (update this to your bot's username)
BOT_USERNAME = "crestvault_bot"

# Investment plans
INVESTMENT_PLANS = {
    "foundation": {
        "name": "🌱 Foundation Plan",
        "min": 25,
        "max": 49,
        "daily_roi": 15,
        "duration_days": 7,
        "total_return": 105,
        "color": "🟢"
    },
    "safe": {
        "name": "🛡️ Safe Plan",
        "min": 50,
        "max": 199,
        "daily_roi": 18,
        "duration_days": 7,
        "total_return": 126,
        "color": "🔵"
    },
    "balanced": {
        "name": "⚖️ Balanced Plan",
        "min": 200,
        "max": 999,
        "daily_roi": 22,
        "duration_days": 7,
        "total_return": 154,
        "color": "🟠"
    },
    "premium": {
        "name": "💎 Premium Plan",
        "min": 1000,
        "max": 10000,
        "daily_roi": 25,
        "duration_days": 14,
        "total_return": 350,
        "color": "🔴"
    }
}

# ==================== DATABASE CLASS ====================

class Database:
    def __init__(self, db_name="crestvault.db"):
        self.db_name = db_name
        self.init_db()
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_name)
    
    def init_db(self):
        """Initialize database tables"""
        conn = self.get_connection()
        c = conn.cursor()
        
        # Users table
        c.execute('''CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            last_name TEXT,
            joined_date TEXT,
            balance REAL DEFAULT 0,
            referral_code TEXT UNIQUE,
            referred_by INTEGER,
            is_admin INTEGER DEFAULT 0,
            is_banned INTEGER DEFAULT 0,
            last_activity TEXT
        )''')
        
        # Transactions table
        c.execute('''CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            type TEXT,
            amount REAL,
            status TEXT DEFAULT 'pending',
            created_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )''')
        
        conn.commit()
        conn.close()
        logger.info("✅ Database initialized")
    
    def add_user(self, user_id, username, first_name, last_name):
        """Add new user to database"""
        conn = self.get_connection()
        c = conn.cursor()
        
        # Generate unique referral code
        referral_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        
        try:
            c.execute('''INSERT OR IGNORE INTO users 
                (user_id, username, first_name, last_name, joined_date, referral_code, last_activity)
                VALUES (?, ?, ?, ?, ?, ?, ?)''',
                (user_id, username, first_name, last_name, 
                 datetime.now().isoformat(), referral_code, datetime.now().isoformat()))
            conn.commit()
            logger.info(f"✅ New user added: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error adding user: {e}")
            return False
        finally:
            conn.close()
    
    def get_user(self, user_id):
        """Get user by ID"""
        conn = self.get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        user = c.fetchone()
        conn.close()
        return user
    
    def update_activity(self, user_id):
        """Update user's last activity"""
        conn = self.get_connection()
        c = conn.cursor()
        c.execute("UPDATE users SET last_activity = ? WHERE user_id = ?", 
                 (datetime.now().isoformat(), user_id))
        conn.commit()
        conn.close()
    
    def get_all_users(self):
        """Get all users"""
        conn = self.get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM users ORDER BY joined_date DESC")
        users = c.fetchall()
        conn.close()
        return users

# Initialize database
db = Database()

# ==================== TELEGRAM BOT CLASS ====================

class TelegramBot:
    """Simple Telegram bot implementation using requests"""
    
    def __init__(self, token):
        self.token = token
        self.base_url = f"https://api.telegram.org/bot{token}"
        self.offset = 0
        self.running = True
        self.handlers = {}
        self.callback_handlers = {}
        
    def _request(self, method, data=None, files=None):
        """Make request to Telegram API"""
        url = f"{self.base_url}/{method}"
        try:
            if files:
                response = requests.post(url, data=data, files=files, timeout=30)
            else:
                response = requests.post(url, json=data, timeout=30)
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Telegram API error: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            logger.error(f"Request error: {e}")
            return None
    
    def send_message(self, chat_id, text, parse_mode=None, reply_markup=None):
        """Send a message"""
        data = {
            "chat_id": chat_id,
            "text": text
        }
        if parse_mode:
            data["parse_mode"] = parse_mode
        if reply_markup:
            data["reply_markup"] = json.dumps(reply_markup)
        
        return self._request("sendMessage", data)
    
    def edit_message(self, chat_id, message_id, text, parse_mode=None, reply_markup=None):
        """Edit a message"""
        data = {
            "chat_id": chat_id,
            "message_id": message_id,
            "text": text
        }
        if parse_mode:
            data["parse_mode"] = parse_mode
        if reply_markup:
            data["reply_markup"] = json.dumps(reply_markup)
        
        return self._request("editMessageText", data)
    
    def answer_callback(self, callback_query_id, text=None):
        """Answer callback query"""
        data = {"callback_query_id": callback_query_id}
        if text:
            data["text"] = text
        
        return self._request("answerCallbackQuery", data)
    
    def get_updates(self):
        """Get updates from Telegram"""
        data = {
            "offset": self.offset,
            "timeout": 30,
            "allowed_updates": ["message", "callback_query"]
        }
        
        result = self._request("getUpdates", data)
        if result and result.get("ok"):
            return result.get("result", [])
        return []
    
    def add_handler(self, command, handler):
        """Add command handler"""
        self.handlers[command] = handler
    
    def add_callback_handler(self, handler):
        """Add callback handler"""
        self.callback_handlers["*"] = handler
    
    def process_updates(self):
        """Process all pending updates"""
        updates = self.get_updates()
        
        for update in updates:
            # Update offset
            self.offset = update["update_id"] + 1
            
            # Handle message
            if "message" in update:
                message = update["message"]
                text = message.get("text", "")
                chat_id = message["chat"]["id"]
                
                # Log incoming message
                logger.info(f"Message from {chat_id}: {text[:50]}")
                
                # Handle commands
                if text.startswith("/"):
                    command = text.split()[0].lower()
                    if command in self.handlers:
                        self.handlers[command](message)
                    elif command == "/start":
                        self.handlers["/start"](message)
            
            # Handle callback query
            if "callback_query" in update:
                callback = update["callback_query"]
                data = callback.get("data", "")
                
                # Log callback
                logger.info(f"Callback from {callback['from']['id']}: {data}")
                
                # Answer callback
                self.answer_callback(callback["id"])
                
                # Handle callback
                for handler in self.callback_handlers.values():
                    handler(callback, data)
    
    def run(self):
        """Main bot loop"""
        logger.info("🤖 Bot started polling...")
        
        while self.running:
            try:
                self.process_updates()
                time.sleep(1)  # Small delay to prevent CPU overload
            except KeyboardInterrupt:
                logger.info("👋 Bot stopped by user")
                self.running = False
                break
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                time.sleep(5)

# ==================== HELPER FUNCTIONS ====================

def create_keyboard(buttons):
    """Create inline keyboard markup"""
    keyboard = []
    for row in buttons:
        keyboard_row = []
        for button in row:
            if isinstance(button, tuple) and len(button) == 2:
                keyboard_row.append({"text": button[0], "callback_data": button[1]})
            else:
                keyboard_row.append({"text": button[0], "callback_data": button[1]})
        keyboard.append(keyboard_row)
    return {"inline_keyboard": keyboard}

def get_user_from_message(message):
    """Extract user info from message"""
    from_user = message.get("from", {})
    return {
        "id": from_user.get("id"),
        "first_name": from_user.get("first_name", "User"),
        "last_name": from_user.get("last_name", ""),
        "username": from_user.get("username", "")
    }

def get_user_from_callback(callback):
    """Extract user info from callback"""
    from_user = callback.get("from", {})
    return {
        "id": from_user.get("id"),
        "first_name": from_user.get("first_name", "User"),
        "last_name": from_user.get("last_name", ""),
        "username": from_user.get("username", "")
    }

# ==================== BOT HANDLERS ====================

def start_command_handler(message):
    """Handle /start command"""
    chat_id = message["chat"]["id"]
    user = get_user_from_message(message)
    
    # Add user to database
    db.add_user(user["id"], user["username"], user["first_name"], user["last_name"])
    db.update_activity(user["id"])
    
    # Create main menu keyboard
    keyboard = create_keyboard([
        [("📊 Dashboard", "dashboard")],
        [("💰 Invest Now", "invest")],
        [("📈 Investment Plans", "plans")],
        [("👤 Profile", "profile")],
        [("🎁 Referral Program", "referral")],
        [("📞 Support", "support")]
    ])
    
    # Add admin button if user is admin
    if user["id"] in ADMIN_IDS:
        keyboard["inline_keyboard"].append([{"text": "⚙️ Admin Panel", "callback_data": "admin"}])
    
    welcome_text = f"""
🌟 **Welcome to {COMPANY_NAME}!** 🌟

Hello {user['first_name']}! We're excited to have you on board.

🚀 **Start your investment journey today:**
• 📈 Choose from 4 profitable plans
• 💰 Daily profit payouts
• 🎁 Earn referral bonuses
• 🔒 Secure and transparent

Use the buttons below to navigate.
    """
    
    bot.send_message(chat_id, welcome_text, "Markdown", keyboard)

def callback_query_handler(callback, data):
    """Handle callback queries"""
    message = callback.get("message", {})
    chat_id = message["chat"]["id"]
    message_id = message["message_id"]
    user = get_user_from_callback(callback)
    
    # Update user activity
    db.update_activity(user["id"])
    
    # Route to appropriate handler based on callback data
    if data == "dashboard":
        show_dashboard(chat_id, message_id, user["id"])
    elif data in ["invest", "plans"]:
        show_invest_plans(chat_id, message_id)
    elif data == "profile":
        show_profile(chat_id, message_id, user["id"])
    elif data == "referral":
        show_referral(chat_id, message_id, user["id"])
    elif data == "support":
        show_support(chat_id, message_id)
    elif data == "back":
        back_to_main(chat_id, message_id, user["id"])
    elif data.startswith("plan_"):
        show_plan_details(chat_id, message_id, data.replace("plan_", ""))
    elif data == "admin":
        admin_panel(chat_id, message_id, user["id"])
    elif data == "admin_stats":
        admin_stats(chat_id, message_id, user["id"])
    elif data == "admin_users":
        admin_users_list(chat_id, message_id, user["id"])

def show_dashboard(chat_id, message_id, user_id):
    """Show user dashboard"""
    user_data = db.get_user(user_id)
    balance = user_data[5] if user_data else 0
    
    text = f"""
📊 **Your Dashboard**

👤 **User ID:** `{user_id}`
💰 **Balance:** ${balance:.2f}
📈 **Active Investments:** 0
    """
    
    keyboard = create_keyboard([
        [("« Back to Main Menu", "back")]
    ])
    
    bot.edit_message(chat_id, message_id, text, "Markdown", keyboard)

def show_invest_plans(chat_id, message_id):
    """Show investment plans"""
    text = "📈 **Choose Your Investment Plan**\n\n"
    
    keyboard_rows = []
    for plan_id, plan in INVESTMENT_PLANS.items():
        text += f"""
{plan['color']} **{plan['name']}**
• Min: ${plan['min']} | Max: ${plan['max']}
• Daily ROI: {plan['daily_roi']}%
• Duration: {plan['duration_days']} days
• Total Return: {plan['total_return']}%

"""
        keyboard_rows.append([(f"{plan['color']} {plan['name']}", f"plan_{plan_id}")])
    
    keyboard_rows.append([("« Back to Main Menu", "back")])
    keyboard = create_keyboard(keyboard_rows)
    
    bot.edit_message(chat_id, message_id, text, "Markdown", keyboard)

def show_plan_details(chat_id, message_id, plan_id):
    """Show specific plan details"""
    plan = INVESTMENT_PLANS.get(plan_id)
    if not plan:
        return
    
    text = f"""
{plan['color']} **{plan['name']}**

💰 **Investment Range:** ${plan['min']} - ${plan['max']}
📊 **Daily ROI:** {plan['daily_roi']}%
⏱️ **Duration:** {plan['duration_days']} days
💵 **Total Return:** {plan['total_return']}%

⚠️ **Demo Version**
To invest, please contact support.
    """
    
    keyboard = create_keyboard([
        [("« Back to Plans", "plans")]
    ])
    
    bot.edit_message(chat_id, message_id, text, "Markdown", keyboard)

def show_profile(chat_id, message_id, user_id):
    """Show user profile"""
    user_data = db.get_user(user_id)
    
    if not user_data:
        return
    
    join_date = datetime.fromisoformat(user_data[4]).strftime("%Y-%m-%d")
    
    text = f"""
👤 **Profile Information**

**User ID:** `{user_id}`
**Username:** @{user_data[1] or 'N/A'}
**Name:** {user_data[2]} {user_data[3] or ''}
**Joined:** {join_date}
**Balance:** ${user_data[5]:.2f}
**Referral Code:** `{user_data[6]}`
    """
    
    keyboard = create_keyboard([
        [("« Back to Main Menu", "back")]
    ])
    
    bot.edit_message(chat_id, message_id, text, "Markdown", keyboard)

def show_referral(chat_id, message_id, user_id):
    """Show referral information"""
    user_data = db.get_user(user_id)
    
    if not user_data:
        return
    
    referral_code = user_data[6]
    
    text = f"""
🎁 **Referral Program**

Earn 5% commission on your referrals' deposits!

🔗 **Your Referral Link:**
`https://t.me/{BOT_USERNAME}?start={referral_code}`

📊 **Statistics:**
• Total Referrals: 0
• Commission Rate: 5%
    """
    
    keyboard = create_keyboard([
        [("« Back to Main Menu", "back")]
    ])
    
    bot.edit_message(chat_id, message_id, text, "Markdown", keyboard)

def show_support(chat_id, message_id):
    """Show support information"""
    text = f"""
📞 **Customer Support**

We're here to help 24/7!

🌐 **Website:** {WEBSITE_URL}
📧 **Email:** {SUPPORT_EMAIL}
💬 **Telegram:** {SUPPORT_USERNAME}

**FAQ:**
• Minimum deposit: $25
• Minimum withdrawal: $10
• Payouts: Daily
• Withdrawal processing: 24-48 hours
    """
    
    keyboard = create_keyboard([
        [("« Back to Main Menu", "back")]
    ])
    
    bot.edit_message(chat_id, message_id, text, "Markdown", keyboard)

def back_to_main(chat_id, message_id, user_id):
    """Return to main menu"""
    keyboard = create_keyboard([
        [("📊 Dashboard", "dashboard")],
        [("💰 Invest Now", "invest")],
        [("📈 Investment Plans", "plans")],
        [("👤 Profile", "profile")],
        [("🎁 Referral Program", "referral")],
        [("📞 Support", "support")]
    ])
    
    # Add admin button if user is admin
    if user_id in ADMIN_IDS:
        keyboard["inline_keyboard"].append([{"text": "⚙️ Admin Panel", "callback_data": "admin"}])
    
    text = f"🌟 **Welcome back to {COMPANY_NAME}!** 🌟\n\nChoose an option:"
    
    bot.edit_message(chat_id, message_id, text, "Markdown", keyboard)

def admin_panel(chat_id, message_id, user_id):
    """Show admin panel"""
    if user_id not in ADMIN_IDS:
        bot.edit_message(chat_id, message_id, "⛔ Unauthorized access", None, None)
        return
    
    # Get statistics
    users = db.get_all_users()
    total_users = len(users)
    
    text = f"""
⚙️ **Admin Panel**

📊 **Statistics:**
• Total Users: {total_users}

Select an option:
    """
    
    keyboard = create_keyboard([
        [("📊 Statistics", "admin_stats")],
        [("👥 User List", "admin_users")],
        [("« Back to Main Menu", "back")]
    ])
    
    bot.edit_message(chat_id, message_id, text, "Markdown", keyboard)

def admin_stats(chat_id, message_id, user_id):
    """Show admin statistics"""
    if user_id not in ADMIN_IDS:
        return
    
    users = db.get_all_users()
    total_users = len(users)
    
    # Count users joined today
    today = datetime.now().date().isoformat()
    new_today = sum(1 for u in users if u[4].startswith(today))
    
    text = f"""
📊 **System Statistics**

👥 Total Users: {total_users}
📈 New Today: {new_today}
🟢 System Status: Online

**Bot is running successfully on Python 3.14!**
    """
    
    keyboard = create_keyboard([
        [("« Back to Admin", "admin")]
    ])
    
    bot.edit_message(chat_id, message_id, text, "Markdown", keyboard)

def admin_users_list(chat_id, message_id, user_id):
    """Show list of users"""
    if user_id not in ADMIN_IDS:
        return
    
    users = db.get_all_users()[:10]  # Show first 10 users
    
    text = "👥 **Recent Users:**\n\n"
    for user in users[:5]:
        text += f"• {user[2]} (@{user[1] or 'N/A'}) - ID: `{user[0]}`\n"
    
    keyboard = create_keyboard([
        [("« Back to Admin", "admin")]
    ])
    
    bot.edit_message(chat_id, message_id, text, "Markdown", keyboard)

# ==================== MAIN ====================

if __name__ == "__main__":
    print("\n" + "="*60)
    print(f"🚀 {COMPANY_NAME} Telegram Bot - Python 3.14 Native")
    print("="*60)
    print(f"✅ Bot Token: {BOT_TOKEN[:10]}...{BOT_TOKEN[-5:]}")
    print(f"👤 Admin IDs: {ADMIN_IDS}")
    print(f"🐍 Python Version: {sys.version}")
    print("="*60)
    
    # Create bot instance
    bot = TelegramBot(BOT_TOKEN)
    
    # Add handlers
    bot.add_handler("/start", start_command_handler)
    bot.add_callback_handler(callback_query_handler)
    
    # Test connection
    print("🔄 Testing connection to Telegram...")
    test = bot._request("getMe")
    if test and test.get("ok"):
        bot_info = test.get("result", {})
        print(f"✅ Connected as: @{bot_info.get('username')}")
    else:
        print("❌ Failed to connect to Telegram. Check your token!")
        sys.exit(1)
    
    # Start bot
    print("✅ Bot is running... Press Ctrl+C to stop")
    print("="*60 + "\n")
    
    try:
        bot.run()
    except KeyboardInterrupt:
        print("\n👋 Bot stopped")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        logger.error(f"Fatal error: {e}", exc_info=True)