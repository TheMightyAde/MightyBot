import subprocess
import sys
import os
from pathlib import Path

import discord as dc
from discord.ext import commands
from discord import app_commands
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
        intents = dc.Intents.default()
        intents.message_content = True
        intents.dm_messages = True

        super().__init__(
            command_prefix=commands.when_mentioned,
            intents=intents,
            allowed_contexts=app_commands.AppCommandContext(
                guild=True, dm_channel=True, private_channel=True
            ),
            allowed_installs=app_commands.AppInstallationType(
                guild=True, user=True
            ),
        )
    async def setup_hook(self):
        # Connect to Wynncraft API
        self.api = await WynnAPI.api()
        print("Wynncraft API initialized!")

        # Load cogs
        for extension in COGS:
            try:
                await self.load_extension(extension)
                print(f"Loaded: {extension}")
            except Exception as e:
                print(f'ERROR LOADING {extension}')
                print(e)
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



bot = MightyBot()

# Example command

@bot.tree.command(name="ping", description = "gives useless ping")
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def ping(interaction: dc.Interaction):
    await interaction.response.send_message("O-oh, I-I  uh. between 1 and 10000000ms")

if __name__ == "__main__":

    tracker = subprocess.Popen([
         sys.executable,
        "-m",
        "tracker.wynnonline"
    ])
    try:
        bot.run(TOKEN)
    finally:
        tracker.terminate()
        tracker.wait()
