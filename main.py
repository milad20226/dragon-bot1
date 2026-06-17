import discord
from discord.ext import commands
import time
import socket
import struct
import threading

# ⚠️ توکن ربات دیسکورد را که در مراحل قبل (بخش Bot در دیسکورد دولوپر) کپی کردی، دقیقاً بین دو کوتیشن زیر بذار:
DISCORD_TOKEN = "MTUxNjczNTM1MzY4MjI2NDA4NA.Geoq11.q1i6Fbassuig4QJXWKIZf_doUNIeVbhJXQ40z4"

# مشخصات سرور ماینکرفت شما
MC_HOST = "dynamic-10.magmanode.com"
MC_PORT = 25797

bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

def pack_varint(d):
    o = b""
    while True:
        b = d & 0x7F
        d >>= 7
        if d != 0:
            b |= 0x80
        o += struct.pack("B", b)
        if d == 0:
            break
    return o

def ping_minecraft():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(4)
        s.connect((MC_HOST, MC_PORT))
        
        # ارسال پکت دست‌تکانی واقعی پروتکل ماینکرفت برای بیدار کردن پورت فایروال هاست
        host_bytes = MC_HOST.encode('utf-8')
        packet = pack_varint(0x00) + pack_varint(765) + pack_varint(len(host_bytes)) + host_bytes + struct.pack('H', MC_PORT) + pack_varint(1)
        packet = pack_varint(len(packet)) + packet
        s.send(packet)
        s.close()
        return True
    except:
        return False

# حلقه‌ای که هر ۳۰ ثانیه سرور ماینکرفت را بیدار نگه می‌دارد
def keep_alive_loop():
    while True:
        success = ping_minecraft()
        if success:
            print("🟢 سیگنال بیدارباش با موفقیت به سرور ماینکرفت فرستاده شد.")
        else:
            print("🔴 سرور ماینکرفت پاسخ نداد (احتمالاً خاموش است).")
        time.sleep(30)

@bot.event
async def on_ready():
    print(f"🤖 ربات دیسکورد با نام {bot.user.name} بیدار شد!")
    await bot.change_presence(activity=discord.Game(name="حفاظت از دراگون کرفت"))
    
    # اجرای سیستم بیدارباش در یک پس‌زمینه جداگانه
    t = threading.Thread(target=keep_alive_loop)
    t.daemon = True
    t.start()

# دستور دیسکوردی برای چک کردن وضعیت از داخل چت دیسکورد
@bot.command()
async def status(ctx):
    if ping_minecraft():
        await ctx.send("🍏 سرور ماینکرفت روشن است و ربات سیگنال‌های زنده نگه‌دارنده را ارسال می‌کند!")
    else:
        await ctx.send("🍎 سرور ماینکرفت خاموش است یا هاست پاسخ نمی‌دهد.")

bot.run(DISCORD_TOKEN)
