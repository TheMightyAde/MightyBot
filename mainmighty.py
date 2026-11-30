
import os
from pathlib import Path

import discord as dc
from discord.ext import commands
from dotenv import load_dotenv
import aiohttp

# For privacy reasons, logging is not imported

from APIs.wynnapi import WynnAPI


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

TOKEN = os.getenv("DISCORD_TOKEN")
WYNN_TOKEN = os.getenv("WYNN_TOKEN")


COGS = [
    "commands.fun",
    "commands.wynncraft",
    "commands.mightyai",
]


class MightyBot(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix="no",
            intents = discord.Intents.default(),
            intents.message_content = True,
            intents.dm_messages = True,
    async def setup_hook(self):
        # Connect to Wynncraft API
        self.api = await WynnAPI.api()
        print("Wynncraft API initialized!")

        # Load cogs
        for extension in COGS:
            await self.load_extension(extension)
            print(f"Loaded: {extension}")

        # Sync slash commands

        synced = await self.tree.sync()
        print(f"Synced {len(synced)} commands.")

    async def on_ready(self):
        print(f"Logged in as {self.user}")
        print("MightyBot is online!")

    async def close(self):
        if hasattr(self, 'api') and self.api:
            await self.api.close()

        await super().close()
    @app_commands.allowed_contexts(
        guilds=True,
        dms = True, # works in dms now :D
        private_channels = True

bot = MightyBot()

if __name__ == "__main__":
    bot.run(TOKEN)

