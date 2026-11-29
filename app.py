import threading
import gradio as gr
from bot import run as run_bot


def start_bot():
    """Runs the Discord bot in the background."""
    try:
        run_bot()
    except Exception as e:
        print(f"Bot error: {e}")


# Run the bot in a background thread immediately
threading.Thread(target=start_bot, daemon=True).start()

# Minimal Gradio interface to keep hosting alive
demo = gr.Interface(
    fn=lambda: "StoryBot is running online on Discord!",
    inputs=None,
    outputs="text",
    title="Discord StoryBot",
    description="Discord StoryBot is online and running in the background."
)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
