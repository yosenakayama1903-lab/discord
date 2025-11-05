import discord
from discord.ext import commands, tasks
import datetime
import os

# --- .env読み込み ---
from dotenv import load_dotenv
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

# --- Bot設定 ---
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)
last_active = {}

@bot.event
async def on_ready():
    print(f"Bot {bot.user} が起動しました。")
    check_afk.start()

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    last_active[message.author.id] = datetime.datetime.now()
    await bot.process_commands(message)

@tasks.loop(minutes=1)
async def check_afk():
    now = datetime.datetime.now()
    for guild in bot.guilds:
        for member in guild.members:
            if member.voice and member.voice.channel:
                last = last_active.get(member.id)
                if not last or (now - last).seconds > 600:
                    try:
                        if "（放置中）" not in member.display_name:
                            await member.edit(nick=f"{member.display_name}（放置中）")
                    except Exception as e:
                        print("ニックネーム変更失敗:", e)
                else:
                    if "（放置中）" in member.display_name:
                        new_name = member.display_name.replace("（放置中）", "")
                        try:
                            await member.edit(nick=new_name)
                        except Exception as e:
                            print("ニックネーム戻し失敗:", e)

bot.run(TOKEN)
