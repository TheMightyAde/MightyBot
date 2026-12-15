
# REQUIRES THE 'APIs' FOLDER
# REQUIRES THE ENTIRE 'tracker' FOLDER

import discord as dc

from discord.ext import commands
from discord import app_commands

import json
import io
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from datetime import datetime, timezone, timedelta

class wynncraft(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.api = bot.api

        # Configure directories
        base_dir = Path(__file__).resolve().parent.parent

        self.tracker = base_dir / "tracker"
        self.online = self.tracker / "Wynncraft Online Database"

    @app_commands.command(
        name="playtime",
        description="Gathers the Weekly Playtime of a Player"
    )
    async def playtime(
        self,
        interaction: dc.Interaction,
        player: str
    ):
        await interaction.response.defer()

        try:
            # Check database directory
            if not self.online.exists():
                await interaction.followup.send(
                    "The online database directory could not be found."
                )
                print('The Online Tracker cannot be found (START IT UP)')
                return

            # Establish weekly time range
            now = datetime.now(timezone.utc)
            cutoff = now - timedelta(days=7)

            online_times = []

            # Read JSON snapshots
            for file_path in self.online.glob("*.json"):

                try:
                    timestamp = int(file_path.stem)

                    snapshot_time = datetime.fromtimestamp(
                        timestamp,
                        timezone.utc
                    )

                    # Ignore snapshots outside the last 7 days
                    if not cutoff <= snapshot_time <= now:
                        continue

                    data = json.loads(
                        file_path.read_text(encoding="utf-8")
                    )

                except (ValueError, OSError, json.JSONDecodeError):
                    continue

                players = data.get("players", {})

                if not isinstance(players, dict):
                    continue

                if player not in players:
                    continue

                online_times.append(timestamp)

            # Sort timestamps chronologically
            online_times.sort()

            if not online_times:
                await interaction.followup.send(
                    f"No tracked playtime found for **{player}** "
                    "during the last seven days."
                    "He has a life."
                )
                return

            # Group playtime by date
            dates = {}

            for timestamp in online_times:

                date = datetime.fromtimestamp(
                    timestamp,
                    timezone.utc
                ).date()

                dates[date] = dates.get(date, 0) + 5

            # Generate seven daily values
            daily_dates = [
                (cutoff.date() + timedelta(days=i))
                for i in range(8)
                ]

            daily_dates = sorted(dates.keys() | {
                now.date() - timedelta(days=i)
                for i in range(7)
            })

            daily_dates = [
                date for date in daily_dates
                if cutoff.date() <= date <= now.date()
            ]

            # Calculate total weekly playtime
            total_minutes = sum(dates.values())

            total_hours = total_minutes // 60
            remaining_minutes = total_minutes % 60

            # Prepare graph
            labels = [
                date.strftime("%a %d")
                for date in daily_dates
            ]

            playtime_hours = [
                dates.get(date, 0) / 60
                for date in daily_dates
            ]
            plt.style.use('dark_background')
            fig, ax = plt.subplots(figsize=(10, 5))

            bars = ax.bar(
                labels,
                playtime_hours
            )

            ax.set_title(f"{player}'s Weekly Playtime")
            ax.set_xlabel("Date")
            ax.set_ylabel("Hours Played")

            ax.grid(axis="y", linestyle="--", alpha=0.5)

            ax.bar_label(
                bars,
                fmt="%.2f",
                padding=3
            )

            fig.tight_layout()

            # Save graph to memory
            image_buffer = io.BytesIO()

            fig.savefig(
                image_buffer,
                format="png",
                dpi=150
            )

            plt.close(fig)

            image_buffer.seek(0)

            # Create Discord attachment
            graph = dc.File(
                image_buffer,
                filename="playtime.png"
            )

            # Create embed
            embed = dc.Embed(
                title=f"{player}'s Weekly Playtime",
                description=(
                    f"**Total Playtime:** "
                    f"{total_hours}h {remaining_minutes}m\n"
                ),
                color=dc.Color.red()
            )

            embed.set_image(url="attachment://playtime.png")

            embed.set_footer(
                text="Made by TheMightyAde"
            )

            await interaction.followup.send(
                embed=embed,
                file=graph
            )

        except Exception as e:
            print(f"Playtime command error: {e}")

            await interaction.followup.send(
                f"DM TheMightyAde {e}."
            )
    @app_commands.command(
        name="stalk_guild",
        description="Gather Guild info as a JSON file"
    )
    async def stalk_guild(self, interaction: dc.Interaction, guild: str):

        await interaction.response.defer()

        try:
            data = await self.api.get_guild(guild)

            if data is None:
                await interaction.followup.send(
                    f"`{guild}` Not Found. (Does not exist)"
                )
                return

            json_data = json.dumps(data, indent=2)

            file = dc.File(
                io.BytesIO(json_data.encode("utf-8")),
                filename=f"{guild}.json"
            )

            await interaction.followup.send(
                content=f"We got your data now :D **{guild}**:",
                file=file
            )

        except Exception as e:
            print(
                f"ERROR: MY CODE BROKE. "
                f"Also {type(e).__name__}: {e}"
            )

            await interaction.followup.send(
                f"ERROR: MY CODE BROKE, Dm TheMightyAde. "
                f"Also `{type(e).__name__}: {e}`"
            )

    @app_commands.command(
        name="warteam",
        description="Gather an estimate of the guilds warteam (Heavily Inaccurate)"
    )
    async def warteam(self, interaction: dc.Interaction, guild: str):

        await interaction.response.defer()

        try:
            data = await self.api.get_guild(guild)

            if data is None:
                await interaction.followup.send(
                    f'{guild} Not Found. (Does not Exist)'
                )
                return

            o_members = []
            rank = []

            online = int(data['online'])
            data = data['members']

            for key in data:

                if key == 'total':
                    continue

                for player in data[key]:

                    p_data = data[key][player]

                    if p_data['online'] is True:
                        o_members.append(player)
                        rank.append(key)

            streamers = online - len(o_members)
            max_size = 5 - streamers

            if max_size <= 0:
                await interaction.followup.send(
                    'Hey, The warrers are in `/stream`.'
                )
                return

            world_v = []
            character_v = []

            for member in o_members:

                p_data = await self.api.get_player(member)

                if p_data is None:
                    world_v.append('N/A')
                    character_v.append('N/A')

                else:
                    world_v.append(p_data.get('server', 'N/A'))
                    character_v.append(p_data.get('type', 'N/A'))

            df = pd.DataFrame({
                'players': o_members,
                'world': world_v,
                'class': character_v
            })

            counts = df['world'].value_counts()
            world_max = counts[counts <= max_size]

            if world_max.empty:
                await interaction.followup.send(
                    'Could not find a suitable warteam.'
                )
                return

            world = world_max.idxmax()

            warteam = df[df['world'] == world].head(max_size)

            await interaction.followup.send(
                f'{warteam} \n help or ban. Also {streamers} people in /stream'
            )

        except Exception as e:
            print(
                f"ERROR: MY CODE BROKE. "
                f"Also {type(e).__name__}: {e}"
            )

            await interaction.followup.send(
                f"ERROR: MY CODE BROKE, DM TheMightyAde. "
                f"Also `{type(e).__name__}: {e}`"
            )

    @app_commands.command(
        name="stalk_player",
        description="Gather Player info as a JSON file"
    )
    async def stalk_player(self, interaction: dc.Interaction, username: str):

        await interaction.response.defer()

        try:
            data = await self.api.get_player(username)

            if data is None:
                await interaction.followup.send(
                    f"`{username}` Not Found (Does Not Exist)."
                )
                return

            json_data = json.dumps(data, indent=2)

            file = dc.File(
                io.BytesIO(json_data.encode("utf-8")),
                filename=f"{username}.json"
            )

            await interaction.followup.send(
                content=f"We got your data now :D **{username}**:",
                file=file
            )

        except Exception as e:
            print(
                f"ERROR: MY CODE BROKE. "
                f"Also {type(e).__name__}: {e}"
            )

            await interaction.followup.send(
                f"ERROR: MY CODE BROKE, Dm TheMightyAde. "
                f"Also `{type(e).__name__}: {e}`"
            )

    @app_commands.command(
        name = "players_guild",
        description = "Returns the name of the guild the player is in"
    )
    async def players_guild(self, interaction: dc.Interaction, username: str):
        try:
            await interaction.response.defer()

            data = await self.api.get_player(username)

            if data is None:
                await interaction.followup.send(f"The player, {username} does not exist")
                return

            data = data['guild']
            if data is None:
                await interaction.followup.send(f"{username} has no guilds detected")
                return

            await interaction.followup.send(f"{username} is in {data['name']} ({data['prefix']}) as a {data['rank']}")
        except Exception as e:
            await interaction.followup.send(f'ERROR: {e}, DM TheMightyAde')

async def setup(bot):
    await bot.add_cog(wynncraft(bot))
