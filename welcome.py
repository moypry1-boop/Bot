import discord
from discord.ext import commands
from discord import app_commands
import json

def get_config():
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except:
        return {}

def save_config(config):
    with open('config.json', 'w') as f:
        json.dump(config, f, indent=4)

def check_admin(interaction: discord.Interaction):
    config = get_config()
    admins = config.get('bot_admins', [])
    if not admins and interaction.user.id == interaction.guild.owner_id:
        return True
    return str(interaction.user.id) in admins

class Welcome(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member):
        config = get_config()
        channel_id = config.get('welcome_channel_id')
        if not channel_id:
            return
            
        channel = self.bot.get_channel(int(channel_id))
        if channel:
            # Get customized text, with defaults
            title = config.get('welcome_message_title', 'أهلاً وسهلاً بك في السيرفر! 🌟')
            desc = config.get('welcome_message_desc', 'يا هلا والله {user}! نورتنا بوجودك.\nأنت العضو رقم `{member_count}` معنا.')
            
            # Format text
            title = title.replace('{user}', member.mention).replace('{member_count}', str(member.guild.member_count)).replace('{server}', member.guild.name)
            desc = desc.replace('{user}', member.mention).replace('{member_count}', str(member.guild.member_count)).replace('{server}', member.guild.name)

            embed = discord.Embed(
                title=title,
                description=desc,
                color=discord.Color.from_rgb(114, 137, 218)
            )
            
            # User Avatar as thumbnail
            embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)
            
            # Animated Image background if set
            image_url = config.get('welcome_image_url')
            if image_url:
                embed.set_image(url=image_url)
                
            embed.set_footer(text=f"نورت سيرفر {member.guild.name}", icon_url=member.guild.icon.url if member.guild.icon else None)

            await channel.send(content=f"مرحباً بك {member.mention}", embed=embed)

    @app_commands.command(name="set_welcome_channel", description="تعيين قناة الترحيب بالأعضاء الجدد")
    async def set_welcome_channel(self, interaction: discord.Interaction, channel: discord.TextChannel):
        if not check_admin(interaction):
            await interaction.response.send_message("عذراً، أنت لست من المتحكمين في البوت. ❌", ephemeral=True)
            return

        config = get_config()
        config['welcome_channel_id'] = str(channel.id)
        save_config(config)
        await interaction.response.send_message(f"تم تعيين القناة {channel.mention} لتكون قناة الترحيب بنجاح ✅", ephemeral=True)

    @app_commands.command(name="set_welcome_image", description="إضافة صورة أو GIF لخلفية الولكم")
    async def set_welcome_image(self, interaction: discord.Interaction, image_url: str):
        if not check_admin(interaction):
            await interaction.response.send_message("عذراً، أنت لست من المتحكمين في البوت. ❌", ephemeral=True)
            return

        config = get_config()
        config['welcome_image_url'] = image_url
        save_config(config)
        
        embed = discord.Embed(title="تم حفظ الصورة بنجاح ✅", description="ستظهر هذه الصورة في ترحيب الأعضاء:", color=discord.Color.green())
        embed.set_image(url=image_url)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="set_welcome_message", description="تغيير رسالة الولكم (العنوان والوصف). استخدم {user} للمنشن و {member_count} لرقم العضو")
    async def set_welcome_message(self, interaction: discord.Interaction, title: str, description: str):
        if not check_admin(interaction):
            await interaction.response.send_message("عذراً، أنت لست من المتحكمين في البوت. ❌", ephemeral=True)
            return

        config = get_config()
        config['welcome_message_title'] = title
        config['welcome_message_desc'] = description
        save_config(config)
        
        await interaction.response.send_message("تم حفظ رسالة الترحيب الجديدة بنجاح! سيتم تطبيقها على الأعضاء الجدد ✅", ephemeral=True)

async def setup(bot):
    await bot.add_cog(Welcome(bot))
