# ==============================================================================
# MODULE: huggingfacebot.py
# Description: Discord AI Bot - AI Chat Command
# Pattern: Facade Pattern
# ==============================================================================

from modules import bot, ai_facade


# ------------------------------------------------------------------------------
# Commands
# ------------------------------------------------------------------------------
@bot.command()
async def chat(ctx, *, prompt: str = None):
    try:
        """Generates an AI response from Hugging Face based on user prompt."""
        if not prompt:
            await ctx.send("Please provide a prompt! Example: `!chat Tell me a story about a dragon.`")
            return
        
        async with ctx.typing():
            response = ai_facade.generate(prompt)
            await ctx.send(response)
    except Exception as error:
        print(error)
        await ctx.send(
            "I couldn't generate a response right now. "
            "Please try again later."
        )
