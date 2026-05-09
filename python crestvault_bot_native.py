"""
CrestVault Growth Bot - Professional Attention Grabbing Version
Engages users with professional content, then directs to website
"""

import os
import sys
import logging
import time
import json
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    import requests
    print("✅ Requests library found")
except ImportError:
    print("📦 Installing requests...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
    import requests
    print("✅ Requests installed")

# ==================== CONFIGURATION ====================

BOT_TOKEN = "8651944666:AAGiFHiWllCTbsMzPZyQB67Mfn8cKPWRCjo"
WEBSITE_URL = "https://crestvaultgrowth.online"
SUPPORT = "@CVG_Customer_Service"
COMPANY_NAME = "CrestVault Growth"

# ==================== PROFESSIONAL BOT ====================

class ProfessionalBot:
    def __init__(self, token):
        self.token = token
        self.base_url = f"https://api.telegram.org/bot{token}"
        self.offset = 0
        
    def send_message(self, chat_id, text, reply_markup=None):
        """Send message with optional keyboard"""
        data = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "Markdown"
        }
        if reply_markup:
            data["reply_markup"] = json.dumps(reply_markup)
        
        try:
            requests.post(f"{self.base_url}/sendMessage", json=data, timeout=10)
        except Exception as e:
            logger.error(f"Error sending message: {e}")
    
    def edit_message(self, chat_id, message_id, text, reply_markup=None):
        """Edit existing message"""
        data = {
            "chat_id": chat_id,
            "message_id": message_id,
            "text": text,
            "parse_mode": "Markdown"
        }
        if reply_markup:
            data["reply_markup"] = json.dumps(reply_markup)
        
        try:
            requests.post(f"{self.base_url}/editMessageText", json=data, timeout=10)
        except Exception as e:
            logger.error(f"Error editing message: {e}")
    
    def answer_callback(self, callback_id):
        """Answer callback query"""
        data = {"callback_query_id": callback_id}
        try:
            requests.post(f"{self.base_url}/answerCallbackQuery", json=data, timeout=10)
        except Exception as e:
            logger.error(f"Error answering callback: {e}")
    
    def send_welcome(self, chat_id, first_name):
        """Send professional welcome message with options"""
        welcome_text = f"""
🌟 **Welcome to {COMPANY_NAME}!** 🌟

Hello {first_name},

Thank you for reaching out to us. We're excited to introduce you to a world of premium investment opportunities.

📌 **What would you like to know about?**

• 💼 **Who We Are** - Learn about our company
• 📈 **Investment Plans** - View our profitable plans
• ✨ **Why Choose Us** - Discover our advantages
• ❓ **FAQ** - Get answers to common questions
• 🌐 **Visit Website** - Go to our official site

Please select an option below:
        """
        
        keyboard = {
            "inline_keyboard": [
                [{"text": "💼 ABOUT US", "callback_data": "about"}],
                [{"text": "📈 INVESTMENT PLANS", "callback_data": "plans"}],
                [{"text": "✨ WHY CHOOSE US", "callback_data": "features"}],
                [{"text": "❓ FAQ", "callback_data": "faq"}],
                [{"text": "🌐 VISIT WEBSITE", "url": WEBSITE_URL}],
                [{"text": "📞 CONTACT SUPPORT", "callback_data": "support"}]
            ]
        }
        
        self.send_message(chat_id, welcome_text, keyboard)
    
    def send_about(self, chat_id, message_id):
        """Send about us information"""
        about_text = f"""
💼 **About {COMPANY_NAME}**

{COMPANY_NAME} is a premier investment platform dedicated to helping individuals achieve financial growth through structured and secure investment opportunities.

**Our Mission:**
To provide accessible, transparent, and profitable investment solutions while maintaining the highest standards of security and customer service.

**Our Vision:**
To become the most trusted name in digital investment platforms, empowering people worldwide to build wealth confidently.

**Founded:** 2024
**Headquarters:** Global Operations
**Regulation:** Fully Compliant

👉 **Visit our website to learn more and start investing!**
        """
        
        keyboard = {
            "inline_keyboard": [
                [{"text": "🌐 VISIT WEBSITE", "url": WEBSITE_URL}],
                [{"text": "« BACK TO MENU", "callback_data": "menu"}]
            ]
        }
        
        self.edit_message(chat_id, message_id, about_text, keyboard)
    
    def send_plans(self, chat_id, message_id):
        """Send investment plans overview"""
        plans_text = f"""
📈 **Our Investment Plans**

We offer carefully structured plans to suit different investment goals:

━━━━━━━━━━━━━━━━━━━
**🌱 FOUNDATION PLAN**
• Minimum: $25
• Daily Returns: 15%
• Duration: 7 Days
• Total Return: 105%
━━━━━━━━━━━━━━━━━━━
**🛡️ SAFE PLAN**
• Minimum: $50
• Daily Returns: 18%
• Duration: 7 Days
• Total Return: 126%
━━━━━━━━━━━━━━━━━━━
**⚖️ BALANCED PLAN**
• Minimum: $200
• Daily Returns: 22%
• Duration: 7 Days
• Total Return: 154%
━━━━━━━━━━━━━━━━━━━
**💎 PREMIUM PLAN**
• Minimum: $1,000
• Daily Returns: 25%
• Duration: 14 Days
• Total Return: 350%
━━━━━━━━━━━━━━━━━━━

✨ **All plans include:**
• Daily profit payouts
• Principal return
• Referral bonuses
• 24/7 monitoring

⚠️ **NOTE:** All investments are processed on our website only.
        """
        
        keyboard = {
            "inline_keyboard": [
                [{"text": "🌐 VISIT WEBSITE", "url": WEBSITE_URL}],
                [{"text": "« BACK TO MENU", "callback_data": "menu"}]
            ]
        }
        
        self.edit_message(chat_id, message_id, plans_text, keyboard)
    
    def send_features(self, chat_id, message_id):
        """Send why choose us information"""
        features_text = f"""
✨ **Why Choose {COMPANY_NAME}?**

━━━━━━━━━━━━━━━━━━━
🔒 **BANK-LEVEL SECURITY**
• Advanced encryption
• Secure transactions
• Regular security audits
━━━━━━━━━━━━━━━━━━━
💰 **DAILY PROFITS**
• Returns credited daily
• Automatic reinvestment
• Transparent calculations
━━━━━━━━━━━━━━━━━━━
🎁 **REFERRAL PROGRAM**
• Earn on referrals
• Multi-level rewards
• Instant commissions
━━━━━━━━━━━━━━━━━━━
📊 **USER DASHBOARD**
• Real-time tracking
• Investment history
• Profit analytics
━━━━━━━━━━━━━━━━━━━
🤝 **24/7 SUPPORT**
• Dedicated team
• Quick responses
• Personal assistance
━━━━━━━━━━━━━━━━━━━
📱 **MOBILE FRIENDLY**
• Access anywhere
• Responsive design
• Easy navigation
━━━━━━━━━━━━━━━━━━━

🚀 **Ready to start? Visit our website today!**
        """
        
        keyboard = {
            "inline_keyboard": [
                [{"text": "🌐 VISIT WEBSITE", "url": WEBSITE_URL}],
                [{"text": "« BACK TO MENU", "callback_data": "menu"}]
            ]
        }
        
        self.edit_message(chat_id, message_id, features_text, keyboard)
    
    def send_faq(self, chat_id, message_id):
        """Send frequently asked questions"""
        faq_text = f"""
❓ **Frequently Asked Questions**

━━━━━━━━━━━━━━━━━━━
**Q: How do I start investing?**
A: Visit our website, register an account, choose a plan, and make a deposit.

━━━━━━━━━━━━━━━━━━━
**Q: What is the minimum investment?**
A: Minimum investment is $25 with our Foundation Plan.

━━━━━━━━━━━━━━━━━━━
**Q: How are profits paid?**
A: Profits are credited to your account daily.

━━━━━━━━━━━━━━━━━━━
**Q: Can I withdraw anytime?**
A: Yes, you can request withdrawal from your dashboard.

━━━━━━━━━━━━━━━━━━━
**Q: Is my money safe?**
A: We use bank-level security and encryption to protect all funds.

━━━━━━━━━━━━━━━━━━━
**Q: How do I contact support?**
A: Email: support@crestvaultgrowth.online
   Telegram: {SUPPORT}

━━━━━━━━━━━━━━━━━━━
**Q: Do you have a referral program?**
A: Yes! Earn commissions on your referrals' deposits.

For more questions, visit our website or contact support.
        """
        
        keyboard = {
            "inline_keyboard": [
                [{"text": "🌐 VISIT WEBSITE", "url": WEBSITE_URL}],
                [{"text": "📞 CONTACT SUPPORT", "callback_data": "support"}],
                [{"text": "« BACK TO MENU", "callback_data": "menu"}]
            ]
        }
        
        self.edit_message(chat_id, message_id, faq_text, keyboard)
    
    def send_support(self, chat_id, message_id):
        """Send support information"""
        support_text = f"""
📞 **Contact Support**

We're here to help you 24/7!

━━━━━━━━━━━━━━━━━━━
📧 **Email:**
support@crestvaultgrowth.online

💬 **Telegram:**
{SUPPORT}

🌐 **Website:**
{WEBSITE_URL}

⏰ **Response Time:**
Within 24 hours

━━━━━━━━━━━━━━━━━━━

For fastest assistance, please include your:
• User ID (if registered)
• Question details
• Screenshots (if applicable)

Our support team will get back to you promptly!
        """
        
        keyboard = {
            "inline_keyboard": [
                [{"text": "📧 EMAIL SUPPORT", "url": f"mailto:support@crestvaultgrowth.online"}],
                [{"text": "💬 TELEGRAM", "url": f"https://t.me/CVG_Customer_Service"}],
                [{"text": "🌐 VISIT WEBSITE", "url": WEBSITE_URL}],
                [{"text": "« BACK TO MENU", "callback_data": "menu"}]
            ]
        }
        
        self.edit_message(chat_id, message_id, support_text, keyboard)
    
    def send_menu(self, chat_id, message_id, first_name):
        """Return to main menu"""
        menu_text = f"""
🌟 **Welcome back to {COMPANY_NAME}!** 🌟

Hello {first_name},

What would you like to know about?

Please select an option below:
        """
        
        keyboard = {
            "inline_keyboard": [
                [{"text": "💼 ABOUT US", "callback_data": "about"}],
                [{"text": "📈 INVESTMENT PLANS", "callback_data": "plans"}],
                [{"text": "✨ WHY CHOOSE US", "callback_data": "features"}],
                [{"text": "❓ FAQ", "callback_data": "faq"}],
                [{"text": "🌐 VISIT WEBSITE", "url": WEBSITE_URL}],
                [{"text": "📞 CONTACT SUPPORT", "callback_data": "support"}]
            ]
        }
        
        self.edit_message(chat_id, message_id, menu_text, keyboard)
    
    def run(self):
        """Main bot loop"""
        print("\n" + "="*60)
        print(f"🚀 {COMPANY_NAME} - Professional Attention Grabbing Bot")
        print("="*60)
        print(f"🌐 Website: {WEBSITE_URL}")
        print(f"💬 Support: {SUPPORT}")
        print("📌 Engaging users with professional content")
        print("📌 Directing all actions to website")
        print("="*60 + "\n")
        
        print("✅ Bot running... Press Ctrl+C to stop\n")
        
        while True:
            try:
                # Get updates
                response = requests.post(
                    f"{self.base_url}/getUpdates",
                    json={"offset": self.offset, "timeout": 10},
                    timeout=15
                )
                
                if response.status_code == 200:
                    updates = response.json().get("result", [])
                    
                    for update in updates:
                        self.offset = update["update_id"] + 1
                        
                        # Handle new messages
                        if "message" in update:
                            chat_id = update["message"]["chat"]["id"]
                            first_name = update["message"]["from"].get("first_name", "Investor")
                            
                            logger.info(f"📨 New user: {first_name} ({chat_id})")
                            self.send_welcome(chat_id, first_name)
                        
                        # Handle callback queries (button presses)
                        if "callback_query" in update:
                            callback = update["callback_query"]
                            chat_id = callback["message"]["chat"]["id"]
                            message_id = callback["message"]["message_id"]
                            data = callback["data"]
                            
                            # Answer callback to remove loading state
                            self.answer_callback(callback["id"])
                            
                            logger.info(f"🖱️ Button pressed: {data}")
                            
                            # Route to appropriate handler
                            if data == "about":
                                self.send_about(chat_id, message_id)
                            elif data == "plans":
                                self.send_plans(chat_id, message_id)
                            elif data == "features":
                                self.send_features(chat_id, message_id)
                            elif data == "faq":
                                self.send_faq(chat_id, message_id)
                            elif data == "support":
                                self.send_support(chat_id, message_id)
                            elif data == "menu":
                                first_name = callback["from"].get("first_name", "Investor")
                                self.send_menu(chat_id, message_id, first_name)
                
                time.sleep(0.5)
                
            except KeyboardInterrupt:
                print("\n👋 Bot stopped")
                break
            except Exception as e:
                logger.error(f"Error: {e}")
                time.sleep(2)

# ==================== START ====================

if __name__ == "__main__":
    bot = ProfessionalBot(BOT_TOKEN)
    bot.run()
