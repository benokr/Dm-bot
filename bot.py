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
    1346002990905163809,  # 두 번째 사람 ID
}


@bot.command()
async def dm(ctx, user_id: int, *, message: str):
    """유저 ID로 아무에게나 DM 보내기"""
    if ctx.author.id not in ALLOWED_IDS:
        await ctx.send("허용된 사람만 쓸 수 있어요.")
        return

    try:
        user = await bot.fetch_user(user_id)
    except discord.NotFound:
        await ctx.send("그 ID의 유저를 찾을 수 없어요.")
        return
    except discord.HTTPException as e:
        await ctx.send(f"유저 조회 실패: {e}")
        return

    if user.bot:
        await ctx.send("봇에게는 DM을 보낼 수 없어요.")
        return

    try:
        await user.send(message)
        await ctx.send(f"`{user}` ({user.id})에게 보냈어요 ✅")
    except discord.Forbidden:
        await ctx.send("상대가 DM을 막아둬서 못 보냈어요.")
    except discord.HTTPException as e:
        await ctx.send(f"전송 실패: {e}")


@bot.command()
async def dm테스트(ctx, count: int, *, message: str):
    if ctx.author.id not in ALLOWED_IDS:
        await ctx.send("허용된 사람만 쓸 수 있어요.")
        return
    count = max(1, min(count, 50))
    for i in range(count):
        try:
            await ctx.author.send(message)
        except discord.Forbidden:
            await ctx.send("DM이 막혀 있어요. 서버 설정에서 DM 허용을 켜주세요.")
            return
        await asyncio.sleep(2)
    await ctx.send(f"{count}개 보냈어요 ✅")


bot.run(os.environ["DISCORD_TOKEN"])
