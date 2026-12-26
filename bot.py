import asyncio
import os
import discord
from discord.ext import commands

# 환경변수 DISCORD_TOKEN 에서 토큰 읽기
TOKEN = os.environ.get("DISCORD_TOKEN")

if not TOKEN:
    raise SystemExit(
        "❌ 환경변수 DISCORD_TOKEN 이 설정되지 않았습니다.\n"
        "Bot-Hosting의 Environment 탭에서 DISCORD_TOKEN 변수를 추가하세요."
    )

# ── !dm 사용 허용 ID ──
ALLOWED_IDS = {
    1552946900066377730,  # 본인 ID
    1346002990905163809,  # 두 번째 사람 ID
    1576863984529834066
}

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
        await ctx.send("인자가 부족해요. `!help me` 로 사용법을 확인하세요.")
    elif isinstance(error, commands.BadArgument):
        await ctx.send(f"인자 형식이 잘못됐어요: {error}")
    else:
        await ctx.send(f"오류: {type(error).__name__}: {error}")
        raise error


@bot.command(name="help")
async def help_cmd(ctx, arg: str = None):
    """!help me — 사용법 안내"""
    if arg != "me":
        await ctx.send("`!help me` 라고 입력해주세요.")
        return

    embed = discord.Embed(
        title="📖 DM 봇 사용법",
        description="아래 명령어를 사용할 수 있어요.",
        color=0x5865F2,
    )
    embed.add_field(
        name="`!dm <사용자ID> <개수> <메시지>`",
        value=(
            "지정한 유저에게 메시지를 **개수만큼** DM으로 보냅니다.\n"
            "• 개수는 1~50 사이 (자동 조정)\n"
            "• 예시: `!dm 123456789012345678 3 안녕하세요!`\n"
            "• 상대가 DM을 막아두면 실패합니다.\n"
            "• **허용된 사람만** 사용 가능합니다."
        ),
        inline=False,
    )
    embed.add_field(
        name="`!help me`",
        value="이 도움말을 다시 표시합니다.",
        inline=False,
    )
    embed.add_field(
        name="💡 사용자 ID 얻는 방법",
        value=(
            "Discord 설정 → **고급** → **개발자 모드** 켜기\n"
            "→ 유저 프로필 우클릭 → **사용자 ID 복사**"
        ),
        inline=False,
    )
    embed.set_footer(text="DM은 상대가 차단했거나 DM 거부 설정이면 전송되지 않습니다.")
    await ctx.send(embed=embed)


@bot.command()
async def dm(ctx, user_id: int, count: int, *, message: str):
    """!dm <사용자ID> <개수> <메시지> — 지정된 사람만 사용 가능"""
    if ctx.author.id not in ALLOWED_IDS:
        await ctx.send("허용된 사람만 쓸 수 있어요.")
        return

    count = max(1, min(count, 999))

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
                f"상대가 DM을 막아둬서 못 보냈어요. (성공 {success}/{count})"
            )
            return
        except discord.HTTPException as e:
            if e.status == 429:
                retry = getattr(e, "retry_after", 3) or 3
                await asyncio.sleep(retry)
                try:
                    await user.send(message)
                    success += 1
                except Exception:
                    pass
            else:
                await ctx.send(f"전송 실패: {e} (성공 {success}/{count})")
                return
        await asyncio.sleep(0)

    await ctx.send(f"`{user}` ({user.id})에게 {success}개 보냈어요 ✅")


# 시작 전 토큰 확인 로그 (토큰 자체는 출력하지 않음)
print(f"🔑 Token loaded: {bool(TOKEN)} (length={len(TOKEN)})")

bot.run(TOKEN)
