# ==============================================================================
# MODULE: bot.py
# Description: Discord Story Bot - Commands & Presentation Layer
# Pattern: Facade Pattern
# Notes: All complexity of database queries, file I/O, story logic, and response
#        engines is completely hidden behind the `facade` interface.
# ==============================================================================

from discord.ext import commands

import huggingfacebot
from modules import bot, facade


# ------------------------------------------------------------------------------
# Events
# ------------------------------------------------------------------------------
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    print(f"Connected servers: {len(bot.guilds)}")
    print(f"Registered Commands: {[cmd.name for cmd in bot.commands]}")
    for guild in bot.guilds:
        print(f"Connected server: {guild}")


@bot.event
async def on_message(message):
    if message.author.bot:
        return

    facade.seed_user(message.author.id)
    await bot.process_commands(message)


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("You're missing something. Try `!help` to see how the command works.")
    elif isinstance(error, commands.CommandNotFound):
        return
    else:
        print(f"Error: {error}")


# ------------------------------------------------------------------------------
# Commands
# ------------------------------------------------------------------------------
@bot.command()
async def test(ctx):
    await ctx.send("Testing successful!")


@bot.command(aliases=["greet"])
async def hello(ctx):
    await ctx.send("Hello! Your favourite bot is online🤭.")


@bot.command()
async def randomstory(ctx):
    story_text = facade.get_random_story()
    await ctx.send(story_text)


@bot.command()
async def story(ctx):
    story_text = facade.start_user_story(ctx.author.id)
    await ctx.send(story_text)


@bot.command()
async def choose(ctx, choice: str):
    if not facade.has_active_story(ctx.author.id):
        await ctx.send("You don't have an active story. Try '!story' first.")
        return

    response = facade.choose_path(ctx.author.id, choice)
    await ctx.send(response)


@bot.command()
async def status(ctx):
    status_text = facade.get_user_status(ctx.author.id)
    await ctx.send(status_text)


# @bot.command()
# async def chat(ctx, *, message: str):
#     response = facade.get_chat_response(message)
#     await ctx.send(response)


@bot.command()
async def support(ctx, *, message: str):
    response = facade.get_support_response(message)
    await ctx.send(response)


@bot.command()
async def commands_help(ctx):
    await ctx.send(
        "**Available commands:**\n"
        "`!hello` - Say hello\n"
        "`!story` - Start a new story\n"
        "`!choose left` - Choose the left path\n"
        "`!choose right` - Choose the right path\n"
        "`!chat <message>` - Have a casual conversation\n"
        "`!support <message>` - Get general wellness support"
    )


# ------------------------------------------------------------------------------
# Main Entry Point
# ------------------------------------------------------------------------------
def main():
    """Initializes and runs the bot through the facade."""
    facade.run(bot)


if __name__ == "__main__":
    main()
