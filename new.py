# new.py - SlayerxDDoS Utility Functions
# Powered by @Slayerxdev | Made by Slayer Owner

import asyncio
import logging
import re
import ipaddress
from datetime import datetime, timedelta
from typing import Tuple, Optional, Dict, List
from telegram import Update
from telegram.ext import ContextTypes
from pymongo import MongoClient

logger = logging.getLogger(__name__)

class SlayerUtils:
    """Utility functions for SlayerxDDoS Bot"""
    
    @staticmethod
    def validate_target(ip: str, port: str, duration: str) -> Tuple[bool, str]:
        """Validate attack target parameters"""
        try:
            # Validate IP
            ip_obj = ipaddress.ip_address(ip)
            if not ip.startswith(('52.', '20.', '14.', '4.', '13.', '100.', '235.')):
                return False, "❌ Invalid IP prefix! Use allowed IP ranges."
            
            # Validate port
            port_num = int(port)
            if not (1 <= port_num <= 65535):
                return False, "❌ Port must be between 1-65535"
            
            # Validate duration
            duration_num = int(duration)
            if not (1 <= duration_num <= 600):
                return False, "❌ Duration must be between 1-600 seconds"
            
            return True, "✅ Target validated successfully"
            
        except ValueError as e:
            return False, f"❌ Invalid input: {str(e)}"
    
    @staticmethod
    def format_attack_message(ip: str, port: int, duration: int, user_credits: int) -> str:
        """Format beautiful attack message"""
        return f"""
╔══════════════════════════════════╗
║         🚀 ATTACK LAUNCHED      ║
╚══════════════════════════════════╝

🎯 *Target:* `{ip}:{port}`
⏰ *Duration:* `{duration} seconds`
💥 *Credits Left:* `{user_credits}`
⚡ *Power:* `MAXIMUM FIREPOWER`

🔰 *Status:* `INITIATING STRIKE...`
📡 *Protocol:* `UDP FLOOD`
🎪 *Threads:* `1024`

🔥 *Powered by @Slayerxdev*
👑 *Slayer Owner - Ultimate Power*
        """
    
    @staticmethod
    def format_completion_message(ip: str, port: int, duration: int, user_credits: int) -> str:
        """Format attack completion message"""
        return f"""
╔══════════════════════════════════╗
║         ✅ ATTACK COMPLETED      ║
╚══════════════════════════════════╝

🎯 *Target:* `{ip}:{port}`
⏰ *Duration:* `{duration} seconds` 
💥 *Credits Left:* `{user_credits}`
📊 *Status:* `TARGET NEUTRALIZED`

✨ *Mission accomplished successfully!*
🔄 *Ready for next target...*

🔥 *Powered by @Slayerxdev*
👑 *Slayer Owner - Elite Service*
        """

class AttackManager:
    """Manage and track attack operations"""
    
    def __init__(self):
        self.active_attacks = {}
        self.attack_history = {}
        self.cooldown_users = {}
    
    async def start_attack(self, user_id: int, target_ip: str, target_port: int, duration: int) -> str:
        """Start a new attack and return attack ID"""
        attack_id = f"{target_ip}_{target_port}_{user_id}_{datetime.now().strftime('%H%M%S')}"
        
        self.active_attacks[attack_id] = {
            'user_id': user_id,
            'target_ip': target_ip,
            'target_port': target_port,
            'duration': duration,
            'start_time': datetime.now(),
            'status': 'running'
        }
        
        # Add to user history
        if user_id not in self.attack_history:
            self.attack_history[user_id] = []
        
        self.attack_history[user_id].append({
            'attack_id': attack_id,
            'target': f"{target_ip}:{target_port}",
            'duration': duration,
            'timestamp': datetime.now()
        })
        
        # Set cooldown
        self.cooldown_users[user_id] = datetime.now()
        
        return attack_id
    
    def can_attack(self, user_id: int) -> Tuple[bool, int]:
        """Check if user can attack (cooldown)"""
        if user_id not in self.cooldown_users:
            return True, 0
        
        last_attack = self.cooldown_users[user_id]
        cooldown_seconds = 60  # 1 minute cooldown
        time_since_last = (datetime.now() - last_attack).total_seconds()
        
        if time_since_last >= cooldown_seconds:
            return True, 0
        else:
            remaining = cooldown_seconds - int(time_since_last)
            return False, remaining
    
    def get_user_stats(self, user_id: int) -> Dict:
        """Get user attack statistics"""
        if user_id not in self.attack_history:
            return {
                'total_attacks': 0,
                'favorite_target': 'None',
                'last_attack': 'Never'
            }
        
        attacks = self.attack_history[user_id]
        total_attacks = len(attacks)
        
        # Find favorite target
        target_count = {}
        for attack in attacks:
            target = attack['target']
            target_count[target] = target_count.get(target, 0) + 1
        
        favorite_target = max(target_count.items(), key=lambda x: x[1])[0] if target_count else 'None'
        last_attack = attacks[-1]['timestamp'].strftime('%Y-%m-%d %H:%M:%S') if attacks else 'Never'
        
        return {
            'total_attacks': total_attacks,
            'favorite_target': favorite_target,
            'last_attack': last_attack
        }

class PremiumSystem:
    """Premium features and user management"""
    
    def __init__(self, mongo_uri: str):
        self.client = MongoClient(mongo_uri)
        self.db = self.client['SLAYERX_PREMIUM']
        self.premium_users = self.db['premium_users']
    
    async def add_premium_user(self, user_id: int, days: int, credits: int = 50):
        """Add user to premium system"""
        expiry_date = datetime.now() + timedelta(days=days)
        
        self.premium_users.update_one(
            {'user_id': user_id},
            {
                '$set': {
                    'expiry_date': expiry_date,
                    'credits': credits,
                    'added_date': datetime.now(),
                    'status': 'active'
                }
            },
            upsert=True
        )
        
        return True
    
    async def check_premium_status(self, user_id: int) -> Dict:
        """Check user premium status"""
        user = self.premium_users.find_one({'user_id': user_id})
        
        if not user:
            return {
                'is_premium': False,
                'message': '❌ Basic User - Upgrade to premium!'
            }
        
        if user['expiry_date'] < datetime.now():
            return {
                'is_premium': False,
                'message': '❌ Premium expired - Renew now!'
            }
        
        days_left = (user['expiry_date'] - datetime.now()).days
        return {
            'is_premium': True,
            'credits': user['credits'],
            'days_left': days_left,
            'expiry_date': user['expiry_date'].strftime('%Y-%m-%d'),
            'message': f'✅ Premium User - {days_left} days left'
        }

class SecurityManager:
    """Security and validation functions"""
    
    @staticmethod
    def sanitize_input(text: str) -> str:
        """Sanitize user input to prevent injection"""
        # Remove potentially dangerous characters
        sanitized = re.sub(r'[;|&$`]', '', text)
        return sanitized.strip()
    
    @staticmethod
    def is_admin(user_id: int) -> bool:
        """Check if user is admin"""
        admins = [8412413769]  # Add more admin IDs here
        return user_id in admins
    
    @staticmethod
    def generate_redeem_code(length: int = 12) -> str:
        """Generate secure redeem code"""
        import secrets
        import string
        
        alphabet = string.ascii_uppercase + string.digits
        return ''.join(secrets.choice(alphabet) for _ in range(length))

class NotificationManager:
    """Handle bot notifications and alerts"""
    
    def __init__(self, bot_token: str):
        self.bot_token = bot_token
    
    async def send_attack_start_notification(self, chat_id: int, target_ip: str, target_port: int, duration: int):
        """Send attack start notification"""
        message = f"""
🚀 *ATTACK INITIATED*

🎯 Target: `{target_ip}:{port}`
⏰ Duration: `{duration}s`
⚡ Power: `MAXIMUM`
🔰 Status: `STRIKE IN PROGRESS`

🔥 SlayerxDDoS is on the mission!
        """
        # Actual sending would be handled by main bot
        return message
    
    async def send_attack_complete_notification(self, chat_id: int, target_ip: str, target_port: int, duration: int):
        """Send attack completion notification"""
        message = f"""
✅ *ATTACK COMPLETED*

🎯 Target: `{target_ip}:{port}`
⏰ Duration: `{duration}s`
📊 Status: `MISSION ACCOMPLISHED`

✨ Target successfully neutralized!
🔄 Ready for next operation.
        """
        return message

# Global instances
slayer_utils = SlayerUtils()
attack_manager = AttackManager()
security_manager = SecurityManager()

# Banner and branding
SLAYER_BANNER = """
╔══════════════════════════════════╗
║      🚀 SLAYERXDDoS BOT 🚀      ║
║    Powered by @Slayerxdev       ║
║      Made by Slayer Owner       ║
╚══════════════════════════════════╝
"""

def get_welcome_message(user_name: str) -> str:
    """Generate welcome message for users"""
    return f"""
{SLAYER_BANNER}

*👋 Welcome {user_name}!*

🚀 *SlayerxDDoS - Ultimate Power*
💥 Professional DDoS Solution
⚡ High-Speed Attack Network
🔐 Secure & Reliable

*🎯 Quick Commands:*
`/attack <ip> <port> <time>` - Launch strike
`/credit` - Check your credits  
`/redeem <code>` - Activate premium
`/stats` - Your attack statistics

*🔥 Powered by @Slayerxdev*
*👑 Made by Slayer Owner*
"""

def get_admin_panel() -> str:
    """Generate admin panel message"""
    return f"""
{SLAYER_BANNER}

*👑 ADMIN CONTROL PANEL*

*📊 Statistics:*
• Active Attacks: {len(attack_manager.active_attacks)}
• Total Users: {len(attack_manager.attack_history)}
• System Status: 🟢 ONLINE

*⚡ Admin Commands:*
`/users` - List all users
`/remove <id>` - Remove user
`/gen <time>` - Generate code
`/approve <id> <credits>` - Approve user
`/credit <id> <credits>` - Add credits

*🔧 System: Powered by @Slayerxdev*
"""

# Utility functions
def format_time(seconds: int) -> str:
    """Format seconds into readable time"""
    if seconds < 60:
        return f"{seconds} seconds"
    elif seconds < 3600:
        return f"{seconds // 60} minutes"
    else:
        return f"{seconds // 3600} hours"

def calculate_attack_power(duration: int) -> str:
    """Calculate and return attack power level"""
    if duration <= 30:
        return "LOW"
    elif duration <= 120:
        return "MEDIUM"
    elif duration <= 300:
        return "HIGH"
    else:
        return "MAXIMUM"

# Export main functions
__all__ = [
    'slayer_utils',
    'attack_manager', 
    'security_manager',
    'SLAYER_BANNER',
    'get_welcome_message',
    'get_admin_panel',
    'format_time',
    'calculate_attack_power'
]

if __name__ == "__main__":
    print("🔧 SlayerxDDoS Utilities Loaded Successfully!")
    print("🚀 Powered by @Slayerxdev")
    print("👑 Made by Slayer Owner")