import os
import asyncio
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

bot.remove_command("help")


@bot.event
async def on_ready():
    print(f"✅ 로그인: {bot.user}")
    print("등록된 명령어:", [c.name for c in bot.commands])


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("인자가 부족해요. 사용법: `!dm <사용자ID> <개수> <메시지>`")
    elif isinstance(error, commands.BadArgument):
        await ctx.send(f"인자 형식이 잘못됐어요: {error}")
    else:
        await ctx.send(f"오류: {type(error).__name__}: {error}")
        raise error


@bot.command(name="help")
async def help_cmd(ctx, arg: str = None):
    if arg != "me":
        await ctx.send("`!help me` 라고 입력해주세요.")
        return
    embed = discord.Embed(title="📖 DM 봇 사용법", color=0x5865F2)
    embed.add_field(
        name="`!dm <사용자ID> <개수> <메시지>`",
        value="지정한 유저에게 개수만큼 DM 전송 (1~50)",
        inline=False,
    )
    embed.add_field(
        name="`!dm테스트 <개수> <메시지>`",
        value="본인에게 DM 테스트",
        inline=False,
    )
    await ctx.send(embed=embed)


@bot.command()
async def dm(ctx, user_id: int, count: int, *, message: str):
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
            await ctx.send(f"상대가 DM을 막아둬서 못 보냈어요. (성공 {success}/{count})")
            return
        except discord.HTTPException as e:
            await ctx.send(f"전송 실패: {e} (성공 {success}/{count})")
            return
        await asyncio.sleep(2)

    await ctx.send(f"`{user}` ({user.id})에게 {success}개 보냈어요 ✅")


@bot.command()
async def dm테스트(ctx, count: int, *, message: str):
    count = max(1, min(count, 50))
    for i in range(count):
        try:
            await ctx.author.send(message)
        except discord.Forbidden:
            await ctx.send("DM이 막혀 있어요.")
            return
        await asyncio.sleep(2)
    await ctx.send(f"{count}개 보냈어요 ✅")


bot.run(os.environ["DISCORD_TOKEN"])
