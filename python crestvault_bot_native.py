"""
CrestVault Growth Bot - Minimal Working Version
Compatible with python-telegram-bot v20+
"""

import os
import sys
import logging
from datetime import datetime

# Force remove any old cached modules
import telegram
import telegram.ext

print(f"Using python-telegram-bot version: {telegram.__version__}")

# Get token from environment
BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    print("ERROR: BOT_TOKEN environment variable not set!")
    sys.exit(1)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import the correct classes
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.constants import ParseMode

# Simple data
WEBSITE_URL = "https://crestvaultgrowth.online"
SUPPORT_EMAIL = "support@crestvaultgrowth.online"

# ==================== COMMAND HANDLERS ====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command"""
    user = update.effective_user
    logger.info(f"User {user.id} started the bot")
    
    keyboard = [
        [InlineKeyboardButton("📈 Investment Plans", callback_data="plans")],
        [InlineKeyboardButton("ℹ️ About", callback_data="about")],
        [InlineKeyboardButton("📞 Contact", callback_data="contact")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"👋 Hello {user.first_name}! Welcome to CrestVault Growth Bot.\n\nChoose an option:",
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button presses"""
    query = update.callback_query
    await query.answer()
    
    if query.data == "plans":
        text = """
📈 **Investment Plans**

• 🌱 Foundation: $25 - 3x return (7 days)
• 🛡️ Safe: $50 - 3x return (7 days)
• ⚖️ Balanced: $200 - 3x return (7 days)
• 💎 Premium: $1000 - 3x return (14 days)

Use /start to return to main menu.
        """
    elif query.data == "about":
        text = f"""
ℹ️ **About CrestVault Growth**

A platform for structured financial growth.

🌐 Website: {WEBSITE_URL}
📧 Email: {SUPPORT_EMAIL}
        """
    elif query.data == "contact":
        text = f"""
📞 **Contact Us**

Website: {WEBSITE_URL}
Email: {SUPPORT_EMAIL}

We're here to help!
        """
    else:
        text = "Unknown option"
    
    # Create back button
    keyboard = [[InlineKeyboardButton("« Back", callback_data="back")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=reply_markup)

async def back_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle back button"""
    query = update.callback_query
    await query.answer()
    await start(update, context)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help command"""
    await update.message.reply_text(
        "Available commands:\n"
        "/start - Start the bot\n"
        "/help - Show this help"
    )

# ==================== MAIN ====================

def main():
    """Main function"""
    print("\n" + "="*50)
    print("🤖 CrestVault Growth Bot Starting...")
    print("="*50)
    print(f"✅ Token configured: {BOT_TOKEN[:10]}...{BOT_TOKEN[-5:]}")
    print(f"🌐 Website: {WEBSITE_URL}")
    print("="*50)
    
    try:
        # Create application
        app = Application.builder().token(BOT_TOKEN).build()
        
        # Add handlers
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("help", help_command))
        app.add_handler(CallbackQueryHandler(button_handler, pattern="^(plans|about|contact)$"))
        app.add_handler(CallbackQueryHandler(back_handler, pattern="^back$"))
        
        print("✅ Bot is running... Press Ctrl+C to stop")
        print("="*50 + "\n")
        
        # Start polling
        app.run_polling(allowed_updates=Update.ALL_TYPES)
        
    except Exception as e:
        print(f"\n❌ Error: {type(e).__name__}: {e}")
        logger.error(f"Failed to start: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
