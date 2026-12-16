import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()


class ForcedTalkBot(commands.Bot):

    def __init__(self):
        super().__init__(
            command_prefix="!",
            intents=intents
        )

    async def setup_hook(self):

        await self.load_extension("commands")

        synced = await self.tree.sync()

        print(f"Synced {len(synced)} slash commands.")

    async def on_ready(self):

        print(f"Logged in as {self.user}")
        print("Bot is online!")


bot = ForcedTalkBot()

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN is missing.")

bot.run(TOKEN)
