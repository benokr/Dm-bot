import os
import asyncio
import discord
from discord.ext import commands
from discord import app_commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.voice_states = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

bot.remove_command("help")


@bot.event
async def on_ready():
    print(f"✅ 로그인: {bot.user}")
    print("등록된 명령어:", [c.name for c in bot.commands])
    try:
        synced = await bot.tree.sync()
        print(f"✅ 슬래시 명령어 동기화: {[c.name for c in synced]}")
    except Exception as e:
        print(f"❌ 슬래시 동기화 실패: {e}")


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("인자가 부족해요. 사용법: `!dm <사용자ID> <개수> <메시지>`")
    elif isinstance(error, commands.BadArgument):
        await ctx.send(f"인자 형식이 잘못됐어요: {error}")
    else:
        await ctx.send(f"오류: {type(error).__name__}: {error}")
        raise error


# ─────────────────────────── 슬래시: 음성 채널 ───────────────────────────

@bot.tree.command(name="입장", description="음성 채널에 잠수 상태로 입장합니다.")
@app_commands.describe(channel="입장할 음성 채널")
async def join(interaction: discord.Interaction, channel: discord.VoiceChannel):
    await interaction.response.defer(ephemeral=True)

    if interaction.guild.voice_client:
        await interaction.followup.send(
            "이미 음성 채널에 접속해 있습니다.", ephemeral=True
        )
        return

    try:
        voice = await channel.connect()
        await voice.guild.change_voice_state(
            channel=channel, self_mute=True, self_deaf=True
        )
        await interaction.followup.send(
            f"✅ {channel.mention} 채널에 입장했습니다.\n"
            "마이크 및 스피커 음소거 상태로 대기합니다.",
            ephemeral=True,
        )
    except discord.Forbidden:
        await interaction.followup.send(
            "음성 채널 접속 권한이 없습니다.", ephemeral=True
        )
    except Exception as e:
        await interaction.followup.send(f"입장 실패: {e}", ephemeral=True)


@bot.tree.command(name="퇴장", description="음성 채널에서 퇴장합니다.")
async def leave(interaction: discord.Interaction):
    voice = interaction.guild.voice_client

    if voice is None:
        await interaction.response.send_message(
            "현재 접속 중인 음성 채널이 없습니다.", ephemeral=True
        )
        return

    await voice.disconnect()
    await interaction.response.send_message("✅ 음성 채널에서 퇴장했습니다.")


@bot.tree.command(name="상태", description="봇의 음성 채널 접속 상태를 확인합니다.")
async def status(interaction: discord.Interaction):
    voice = interaction.guild.voice_client

    if voice is None:
        message = "현재 음성 채널에 접속해 있지 않습니다."
    else:
        message = f"접속 채널: {voice.channel.mention}\n상태: 음성 연결 대기"

    await interaction.response.send_message(message, ephemeral=True)


# ─────────────────────────── 접두사: DM / 도움말 ───────────────────────────

@bot.command(name="help")
async def help_cmd(ctx, arg: str = None):
    """!help me — 사용법 안내"""
    if arg != "me":
        await ctx.send("`!help me` 라고 입력해주세요.")
        return

    embed = discord.Embed(
        title="📖 봇 사용법",
        description="아래 명령어를 사용할 수 있어요.",
        color=0x5865F2,
    )
    embed.add_field(
        name="`!dm <사용자ID> <개수> <메시지>`",
        value=(
            "지정한 유저에게 메시지를 **개수만큼** DM으로 보냅니다.\n"
            "• 개수는 1~50 사이 (자동 조정)\n"
            "• 예시: `!dm 123456789012345678 3 안녕하세요!`"
        ),
        inline=False,
    )
    embed.add_field(
        name="`!dm테스트 <개수> <메시지>`",
        value="**본인에게** 메시지를 개수만큼 DM으로 보내 테스트합니다.",
        inline=False,
    )
    embed.add_field(
        name="`/입장 <채널>` `/퇴장` `/상태`",
        value="음성 채널 입장 / 퇴장 / 상태 확인 (슬래시 명령어)",
        inline=False,
    )
    embed.add_field(
        name="`!help me`",
        value="이 도움말을 다시 표시합니다.",
        inline=False,
    )
    await ctx.send(embed=embed)


@bot.command()
async def dm(ctx, user_id: int, count: int, *, message: str):
    """!dm <사용자ID> <개수> <메시지> — 누구나 사용 가능"""
    count = max(1, min(count, 1000))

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


@bot.command()
async def dm테스트(ctx, count: int, *, message: str):
    """본인에게 DM 여러 번 보내기 — 누구나 사용 가능"""
    count = max(1, min(count, 1000))
    for i in range(count):
        try:
            await ctx.author.send(message)
        except discord.Forbidden:
            await ctx.send("DM이 막혀 있어요. 서버 설정에서 DM 허용을 켜주세요.")
            return
        except discord.HTTPException as e:
            if e.status == 429:
                retry = getattr(e, "retry_after", 3) or 3
                await asyncio.sleep(retry)
                try:
                    await ctx.author.send(message)
                except Exception:
                    pass
            else:
                await ctx.send(f"전송 실패: {e}")
                return
        await asyncio.sleep(0)
    await ctx.send(f"{count}개 보냈어요 ✅")


bot.run(os.environ["DISCORD_TOKEN"])
