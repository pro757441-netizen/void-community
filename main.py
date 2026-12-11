import asyncio
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.guilds = True
intents.message_content = True

bot = commands.Bot(command_prefix=".", intents=intents)


@bot.event
async def on_message(message: discord.Message):
   if message.author.bot or not message.guild:
       return

   if message.content.strip() == ".cimitero":
       if not message.author.guild_permissions.administrator:
           await message.channel.send("Permesso **Amministratore** richiesto.")
           return

       guild = message.guild

       # 1. Elimina tutti i canali (prima non-categorie, poi categorie) in parallelo a piccoli gruppi
       canali = list(guild.channels)
       canali_ordinati = sorted(canali, key=lambda c: isinstance(c, discord.CategoryChannel))

       await asyncio.gather(
           *(
               channel.delete(reason="Eliminazione canali tramite .cimitero")
               for channel in canali_ordinati
           ),
           return_exceptions=True,
       )

       # 2. Crea 70 canali e invia 10 messaggi in ciascuno appena creato
       async def crea_e_popola(indice: int):
           try:
               canale = await guild.create_text_channel(
                   name="cimitero",
                   reason=f"Creazione canale cimitero ({indice + 1}/70)",
               )
           except discord.HTTPException as e:
               print(f"Errore creazione canale {indice + 1}: {e}")
               return

           await asyncio.gather(
               *(canale.send("/cimitero on top") for _ in range(10)),
               return_exceptions=True,
           )

       # A gruppi per non saturare subito la coda HTTP loc
       # ed evitare blocchi troppo lunghi
       dimensione_blocco = 10
       for i in range(0, 70, dimensione_blocco):
           blocco = [crea_e_popola(idx) for idx in range(i, min(i + dimensione_blocco, 70))]
           await asyncio.gather(*blocco)

       return

   await bot.process_commands(message)

bot.run("MTU2OTcyNzA0OTMwNjk5NjgzNw.GK-QcD.0VI4YGeRkGynjsXRpW6TGlf8do0uQ-oDjnw5UM")
