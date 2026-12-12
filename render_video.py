import asyncio
import os
import edge_tts
from moviepy.editor import ColorClip, TextClip, CompositeVideoClip, AudioFileClip

SCRIPT_FILE = "script.txt"
VOICE_FILE = "voice.mp3"
OUTPUT_FILE = "final_video.mp4"
VOICE = "en-US-ChristopherNeural"

async def generate_voice(text, output_path):
    communicate = edge_tts.Communicate(text, VOICE, rate="+10%")
    await communicate.save(output_path)

def build_video():
    if not os.path.exists(SCRIPT_FILE):
        with open(SCRIPT_FILE, "w", encoding="utf-8") as f:
            f.write("Most people waste hours editing videos manually. Now, one prompt builds the entire clip in seconds.")

    with open(SCRIPT_FILE, "r", encoding="utf-8") as f:
        script_text = f.read().strip()

    asyncio.run(generate_voice(script_text, VOICE_FILE))
    audio = AudioFileClip(VOICE_FILE)
    duration = audio.duration

    bg = ColorClip(size=(1080, 1920), color=(15, 15, 22), duration=duration)

    words = script_text.split()
    chunk_size = 3
    chunks = [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]
    chunk_duration = duration / max(len(chunks), 1)

    caption_clips = []
    for idx, chunk in enumerate(chunks):
        txt = (
            TextClip(
                chunk.upper(),
                fontsize=85,
                color="white",
                font="DejaVu-Sans-Bold",
                stroke_color="black",
                stroke_width=4,
                method="caption",
                size=(920, None),
            )
            .set_position("center")
            .set_start(idx * chunk_duration)
            .set_duration(chunk_duration)
        )
        caption_clips.append(txt)

    final = CompositeVideoClip([bg] + caption_clips).set_audio(audio)
    final.write_videofile(OUTPUT_FILE, fps=30, codec="libx264", audio_codec="aac")

if __name__ == "__main__":
    build_video()
