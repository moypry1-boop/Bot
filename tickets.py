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

class TicketCloseView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="إغلاق التذكرة 🔒", style=discord.ButtonStyle.danger, custom_id="close_ticket_btn")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.channel.name.startswith('ticket-'):
            return
            
        embed = discord.Embed(
            title="جاري إغلاق التذكرة...",
            description="سيتم مسح هذه الغرفة بالكامل بعد 5 ثواني ⏳",
            color=discord.Color.red()
        )
        await interaction.response.send_message(embed=embed)
        await discord.utils.sleep_until(discord.utils.utcnow() + discord.utils.timedelta(seconds=5))
        try:
            await interaction.channel.delete()
        except:
            pass

class TicketOpenView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="فتح تذكرة 📩", style=discord.ButtonStyle.primary, custom_id="open_ticket_btn", emoji="🎫")
    async def open_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        config = get_config()
        category_id = config.get('ticket_category_id')
        category = None
        if category_id:
            category = interaction.guild.get_channel(int(category_id))

        # Check if user already has a ticket
        existing_channel = discord.utils.get(interaction.guild.channels, name=f"ticket-{interaction.user.name.lower()}")
        if existing_channel:
            await interaction.response.send_message(f"لديك تذكرة مفتوحة بالفعل هنا: {existing_channel.mention} ⚠️", ephemeral=True)
            return

        overwrites = {
            interaction.guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True, attach_files=True, embed_links=True),
            interaction.guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }

        try:
            channel = await interaction.guild.create_text_channel(
                name=f"ticket-{interaction.user.name}",
                category=category,
                overwrites=overwrites
            )

            # Premium welcome ticket embed
            embed = discord.Embed(
                title="تذكرة دعم فني 🛠️",
                description=f"أهلاً وسهلاً بك {interaction.user.mention} في تذكرتك الخاصة.\n\n"
                            "**يرجى كتابة الآتي لمساعدتنا في خدمتك بشكل أسرع:**\n"
                            "1️⃣ سبب فتح التذكرة أو طبيعة المشكلة.\n"
                            "2️⃣ أرفق أي صور أو تفاصيل إضافية إن وجدت.\n\n"
                            "*الإدارة سترد عليك في أقرب وقت، شكراً لانتظارك! ❤️*",
                color=discord.Color.from_rgb(43, 45, 49)
            )
            embed.set_thumbnail(url=interaction.user.avatar.url if interaction.user.avatar else interaction.user.default_avatar.url)
            embed.set_footer(text=f"Ticket Support • {interaction.guild.name}", icon_url=interaction.guild.icon.url if interaction.guild.icon else None)
            
            await channel.send(f"{interaction.user.mention} | <@&{config.get('admin_role_id', '')}>", embed=embed, view=TicketCloseView())
            await interaction.response.send_message(f"تم فتح التذكرة بنجاح: {channel.mention} ✅", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"حدث خطأ أثناء فتح التذكرة، تأكد من صلاحيات البوت. ❌", ephemeral=True)

class Tickets(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.bot.add_view(TicketOpenView())
        self.bot.add_view(TicketCloseView())

    @app_commands.command(name="set_ticket_panel", description="إرسال لوحة التحكم لفتح التذاكر في هذه القناة")
    async def set_ticket_panel(self, interaction: discord.Interaction):
        if not check_admin(interaction):
            await interaction.response.send_message("عذراً، أنت لست من المتحكمين في البوت. ❌", ephemeral=True)
            return

        embed = discord.Embed(
            title="تواصل مع فريق الدعم 📞",
            description="هل تحتاج إلى مساعدة أو تواجه مشكلة معينة؟ فريق الإدارة متواجد لخدمتك!\n\n"
                        "**للتواصل معنا:**\n"
                        "يرجى الضغط على الزر أدناه لفتح تذكرة خاصة بك للتحدث مع الإدارة بحرية.",
            color=discord.Color.from_rgb(88, 101, 242) # Discord blurple
        )
        embed.set_footer(text="يمنع فتح تذاكر لأسباب غير هامة ⚠️")
        
        # Optional image to make it look luxurious
        embed.set_image(url="https://images-ext-1.discordapp.net/external/vL0_Z2Wz8l5I2aI4_g0nQvO3mNn_d4r1G_p0Hk_PzYI/https/media.discordapp.net/attachments/1093196942189609040/1155913217462054992/line.gif")

        await interaction.channel.send(embed=embed, view=TicketOpenView())
        await interaction.response.send_message("تم إنشاء لوحة التذاكر الفخمة بنجاح ✅", ephemeral=True)

    @app_commands.command(name="set_ticket_category", description="تحديد قسم الـ Category الذي تفتح فيه التذاكر")
    async def set_ticket_category(self, interaction: discord.Interaction, category: discord.CategoryChannel):
        if not check_admin(interaction):
            await interaction.response.send_message("عذراً، أنت لست من المتحكمين في البوت. ❌", ephemeral=True)
            return

        config = get_config()
        config['ticket_category_id'] = str(category.id)
        save_config(config)
            
        await interaction.response.send_message(f"تم تعيين قسم التذاكر إلى {category.name} بنجاح ✅", ephemeral=True)

async def setup(bot):
    await bot.add_cog(Tickets(bot))
