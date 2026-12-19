import os
import asyncio
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ⚠️ 반드시 명령어 정의보다 먼저!
bot.remove_command("help")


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
        name="`!help me`",
        value="이 도움말을 다시 표시합니다.",
        inline=False,
    )
    await ctx.send(embed=embed)


# ... 이하 dm, dm테스트 동일 ...

bot.run(os.environ["DISCORD_TOKEN"])
