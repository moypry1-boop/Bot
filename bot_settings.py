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

class BotSettings(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="add_admin", description="إضافة متحكم في البوت عن طريق الأيدي (ID)")
    async def add_admin(self, interaction: discord.Interaction, user_id: str):
        if not check_admin(interaction):
            await interaction.response.send_message("عذراً، أنت لست من المتحكمين في البوت. ❌", ephemeral=True)
            return
        
        if not user_id.isdigit():
            await interaction.response.send_message("الرجاء إدخال ID صحيح (أرقام فقط) ❌", ephemeral=True)
            return

        config = get_config()
        admins = config.get('bot_admins', [])
        
        if user_id in admins:
            await interaction.response.send_message("هذا الشخص موجود بالفعل كسؤول يمتلك تحكم كامل بالميزات. ⚠️", ephemeral=True)
            return
            
        admins.append(user_id)
        config['bot_admins'] = admins
        save_config(config)
        
        await interaction.response.send_message(f"تمت إضافة المتحكم بالـ ID `{user_id}` بنجاح. الآن يمكنه استخدام أوامر إعدادات البوت! ✅", ephemeral=True)

    @app_commands.command(name="remove_admin", description="حذف متحكم في البوت عن طريق الأيدي (ID)")
    async def remove_admin(self, interaction: discord.Interaction, user_id: str):
        if not check_admin(interaction):
            await interaction.response.send_message("عذراً، أنت لست من المتحكمين في البوت. ❌", ephemeral=True)
            return

        config = get_config()
        admins = config.get('bot_admins', [])
        
        if user_id not in admins:
            await interaction.response.send_message("هذا الشخص غير موجود في قائمة المتحكمين. ⚠️", ephemeral=True)
            return
            
        if user_id == str(interaction.user.id) and len(admins) == 1:
            await interaction.response.send_message("لا يمكنك إزالة نفسك لأنك المتحكم الوحيد بالبوت حالياً! ❌", ephemeral=True)
            return

        admins.remove(user_id)
        config['bot_admins'] = admins
        save_config(config)
        
        await interaction.response.send_message(f"تمت إزالة المتحكم بالـ ID `{user_id}`. لم يعد بإمكانه استخدام أوامر البوت ✅", ephemeral=True)


    @app_commands.command(name="set_bot_name", description="تغيير اسم البوت (ملاحظة: ديسكورد يسمح بتغيير الاسم مرتين فقط كل ساعة)")
    async def set_bot_name(self, interaction: discord.Interaction, name: str):
        if not check_admin(interaction):
            await interaction.response.send_message("عذراً، أنت لست من المتحكمين في البوت. ❌", ephemeral=True)
            return
            
        try:
            await self.bot.user.edit(username=name)
            await interaction.response.send_message(f"تم تغيير اسم البوت بنجاح إلى: **{name}** ✅", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"حدث خطأ أثناء تغيير الاسم (قد تكون تجاوزت الحد المسموح به من ديسكورد):\n`{e}`", ephemeral=True)

    @app_commands.command(name="set_bot_avatar", description="تغيير اللوجو (الصورة الرمزية) الخاصة بالبوت")
    async def set_bot_avatar(self, interaction: discord.Interaction, image: discord.Attachment):
        if not check_admin(interaction):
            await interaction.response.send_message("عذراً، أنت لست من المتحكمين في البوت. ❌", ephemeral=True)
            return
            
        try:
            if not image.content_type or not image.content_type.startswith('image/'):
                await interaction.response.send_message("الرجاء إرفاق صورة صحيحة ❌", ephemeral=True)
                return

            image_data = await image.read()
            await self.bot.user.edit(avatar=image_data)
            await interaction.response.send_message("تم تغيير صورة البوت (اللوجو) بنجاح ✨", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"حدث خطأ أثناء تغيير الصورة:\n`{e}`", ephemeral=True)

async def setup(bot):
    await bot.add_cog(BotSettings(bot))
