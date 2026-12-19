import os
import asyncio
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.command()
async def dm(ctx, user_id: int, count: int, *, message: str):
    """!dm <사용자ID> <개수> <메시지> — 누구나 사용 가능"""
    count = max(1, min(count, 50))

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

    success = 0
    for i in range(count):
        try:
            await user.send(message)
            success += 1
        except discord.Forbidden:
            await ctx.send(
                f"상대가 DM을 막아둬서 못 보냈어요. "
                f"(성공 {success}/{count})"
            )
            return
        except discord.HTTPException as e:
            await ctx.send(f"전송 실패: {e} (성공 {success}/{count})")
            return
        await asyncio.sleep(2)

    await ctx.send(f"`{user}` ({user.id})에게 {success}개 보냈어요 ✅")


@bot.command()
async def dm테스트(ctx, count: int, *, message: str):
    """본인에게 DM 여러 번 보내기 — 누구나 사용 가능"""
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
