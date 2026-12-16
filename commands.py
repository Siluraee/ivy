import discord
from discord import app_commands
from discord.ext import commands


class BotCommands(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.webhooks = {}

    async def get_webhook(self, channel):

        if channel.id in self.webhooks:
            return self.webhooks[channel.id]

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

        self.webhooks[channel.id] = webhook

        return webhook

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

        avatar = user.display_avatar.with_static_format(
            "png"
        ).with_size(256)

        username = f"{user.display_name[:65]} [ForcedTalk]"

        try:

            for attempt in range(2):

                webhook = await self.get_webhook(channel)

                try:

                    await webhook.send(
                        content=message,
                        username=username,
                        avatar_url=str(avatar.url),
                        allowed_mentions=discord.AllowedMentions.none(),
                        wait=True
                    )

                    break

                except discord.NotFound:

                    self.webhooks.pop(channel.id, None)

                    if attempt == 1:
                        raise

            await interaction.followup.send(
                "Message sent!",
                ephemeral=True
            )

        except discord.Forbidden:

            await interaction.followup.send(
                "Missing webhook permissions.",
                ephemeral=True
            )

        except discord.HTTPException:

            await interaction.followup.send(
                "Failed to send the message.",
                ephemeral=True
            )


async def setup(bot):
    await bot.add_cog(BotCommands(bot))
