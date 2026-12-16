import discord
from discord import app_commands
from discord.ext import commands


class BotCommands(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="forcedtalk",
        description="make anyone say whatever you want"
    )
    @app_commands.guild_only()
    @app_commands.describe(
        user="Choose a user",
        message="What do you want them to say?"
    )
    async def forcedtalk(
        self,
        interaction: discord.Interaction,
        user: discord.Member,
        message: str
    ):

        channel = interaction.channel

        if not isinstance(channel, discord.TextChannel):
            await interaction.response.send_message(
                "Use this command in a text channel.",
                ephemeral=True
            )
            return

        if not message.strip() or len(message) > 2000:
            await interaction.response.send_message(
                "Enter a message between 1 and 2000 characters.",
                ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)

        try:

            webhooks = await channel.webhooks()

            webhook = discord.utils.get(
                webhooks,
                name="ForcedTalk",
                user=self.bot.user
            )

            if webhook is None:
                webhook = await channel.create_webhook(
                    name="ForcedTalk"
                )

            attribution = discord.Embed(
                description=(
                    "Simulated message via ForcedTalk\n"
                    f"Requested by {interaction.user.display_name}"
                ),
                color=0x808080
            )

            await webhook.send(
                content=message,
                username=user.display_name[:80],
                avatar_url=str(user.display_avatar.url),
                embed=attribution,
                allowed_mentions=discord.AllowedMentions.none(),
                wait=True
            )

            await interaction.followup.send(
                "Message sent!",
                ephemeral=True
            )

        except discord.Forbidden:

            await interaction.followup.send(
                "I need Manage Webhooks and Send Messages permissions.",
                ephemeral=True
            )

        except discord.HTTPException:

            await interaction.followup.send(
                "Failed to send the message.",
                ephemeral=True
            )


async def setup(bot):
    await bot.add_cog(BotCommands(bot))
