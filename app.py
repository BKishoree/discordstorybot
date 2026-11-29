try:
    import spaces
    gpu_decorator = spaces.GPU
except ImportError:
    def gpu_decorator(fn):
        return fn

import threading
import gradio as gr
from bot import run as run_discord_bot


def start_bot():
    """Runs the Discord bot in the background."""
    try:
        run_discord_bot()
    except Exception as e:
        print(f"Bot error: {e}")


# Run the bot in a background thread immediately
threading.Thread(target=start_bot, daemon=True).start()


@gpu_decorator
def bot_status(message: str = ""):
    return "StoryBot is running online on Discord!"


# Gradio interface to satisfy ZeroGPU and keep hosting alive
demo = gr.Interface(
    fn=bot_status,
    inputs=gr.Textbox(label="Status Check", value="Status check", interactive=True),
    outputs="text",
    title="Discord StoryBot",
    description="Discord StoryBot is online and running in the background."
)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
