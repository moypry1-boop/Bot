import discord
from discord.ext import commands
import re

class Protection(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.link_pattern = re.compile(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+')

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or message.guild is None:
            return

        # تجاوز من لديهم صلاحيات الإدارة أو إدارة الرسائل
        if message.author.guild_permissions.manage_messages or message.author.guild_permissions.administrator:
            return

        deleted = False

        # حماية من الروابط 
        if self.link_pattern.search(message.content):
            try:
                await message.delete()
                deleted = True
                warning = await message.channel.send(f"{message.author.mention}، يمنع إرسال الروابط في هذا السيرفر! 🚫")
                await warning.delete(delay=5)
            except Exception:
                pass
        
        # حماية من المنشن المزعج (أكثر من 4 أشخاص في رسالة واحدة)
        if not deleted and len(message.mentions) > 4:
            try:
                await message.delete()
                deleted = True
                warning = await message.channel.send(f"{message.author.mention}، يمنع عمل منشن لعدد كبير من الأشخاص! ⚠️")
                await warning.delete(delay=5)
            except Exception:
                pass


async def setup(bot):
    await bot.add_cog(Protection(bot))
