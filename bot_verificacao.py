import discord
from discord.ext import commands
import os
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = os.getenv("GUILD_ID")
VERIFIED_ROLE_NAME = "✅ Membro Verificado"

if not TOKEN or not GUILD_ID:
    print("ERRO CRÍTICO: As variáveis 'DISCORD_TOKEN' ou 'GUILD_ID' não foram encontradas no arquivo .env.")
    exit()

class PersistentVerificationView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Verificar", style=discord.ButtonStyle.success, custom_id="persistent_verification_button")
    async def verify_button_callback(self, interaction: discord.Interaction, button: discord.ui.Button):
        role = discord.utils.get(interaction.guild.roles, name=VERIFIED_ROLE_NAME)
        if role is None:
            await interaction.response.send_message(
                "❌ Ocorreu um erro: O cargo de verificação não foi encontrado no servidor.",
                ephemeral=True
            )
            return
        if role in interaction.user.roles:
            await interaction.response.send_message("✅ Você já está verificado.", ephemeral=True)
            return
        try:
            await interaction.user.add_roles(role)
            await interaction.response.send_message(
                "🎉 Verificação concluída com sucesso! Bem-vindo(a) ao servidor!",
                ephemeral=True
            )
        except discord.Forbidden:
            await interaction.response.send_message(
                "❌ Ocorreu um erro: Eu não tenho permissão para te dar este cargo.",
                ephemeral=True
            )
        except Exception as e:
            print(f"Ocorreu um erro inesperado: {e}")
            await interaction.response.send_message(
                "❌ Ocorreu um erro inesperado. Tente novamente mais tarde.",
                ephemeral=True
            )

class VerificationBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.members = True
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        self.add_view(PersistentVerificationView())
        await self.tree.sync(guild=discord.Object(id=GUILD_ID))

    async def on_ready(self):
        print(f'✅ Bot conectado como {self.user}')
        print(f'✅ Operando no servidor com ID: {GUILD_ID}')
        print('---')

bot = VerificationBot()

@bot.hybrid_command(
    name="enviarverificacao",
    description="Envia a mensagem de verificação com o botão neste canal.",
    guild=discord.Object(id=GUILD_ID)
)
async def send_verification_message(ctx: commands.Context):
    embed = discord.Embed(
        title="👋 Bem-vindo(a) à Verificação!",
        description=(
            "Para garantir a segurança e a boa convivência de todos, pedimos que você se verifique.\n\n"
            "Clique no botão **Verificar** abaixo para ganhar acesso a todos os nossos canais."
        ),
        color=discord.Color.green()
    )
    embed.set_footer(text=f"Sistema de verificação de {ctx.guild.name}")
    await ctx.send(embed=embed, view=PersistentVerificationView())
    if ctx.interaction:
        await ctx.interaction.response.send_message("Mensagem de verificação enviada!", ephemeral=True)

bot.run(TOKEN)
