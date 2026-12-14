import os
import asyncio
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

ALLOWED_IDS = {
    1552946900066377730,  # 본인 ID
    987654321098765432,  # 두 번째 사람 ID
}

@bot.command()
@commands.guild_only()
@commands.has_permissions(administrator=True)
async def dm(ctx, user: discord.Member, *, message: str):
    try:
        await user.send(message)
        await ctx.send("보냈어요 ✅")
    except discord.Forbidden:
        await ctx.send("상대가 DM을 막아둬서 못 보냈어요.")

@bot.command()
async def dm테스트(ctx, count: int, *, message: str):
    if ctx.author.id not in ALLOWED_IDS:
        await ctx.send("허용된 사람만 쓸 수 있어요.")
        return
    count = max(1, min(count, 50))
    for i in range(count):
        try:
            await ctx.author.send(f"[{i+1}/{count}] {message}")
        except discord.Forbidden:
            await ctx.send("DM이 막혀 있어요. 서버 설정에서 DM 허용을 켜주세요.")
            return
        await asyncio.sleep(2)
    await ctx.send(f"{count}개 보냈어요 ✅")

bot.run(os.environ["DISCORD_TOKEN"])
