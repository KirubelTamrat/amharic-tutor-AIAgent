import os
import openai
import streamlit as st
from dotenv import load_dotenv
from gtts import gTTS
from pydub import AudioSegment

# Load OpenAI API key from .env
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

# Create audio folder to save speech files
os.makedirs("audio", exist_ok=True)

# Streamlit app config
st.set_page_config(page_title="Amharic Tutor", page_icon="🎙️")
st.title("🗣️ Amharic AI Voice Tutor")
st.markdown("Speak or type and your AI tutor will respond in Amharic!")

# Upload voice file (mp3 or wav)
uploaded_audio = st.file_uploader("🎤 Upload your voice (MP3 or WAV)", type=["mp3", "wav"])

# Prepare user input
user_input = ""
if uploaded_audio:
    with st.spinner("Transcribing..."):
        transcript = openai.Audio.transcribe("whisper-1", uploaded_audio)
        user_input = transcript["text"]
        st.markdown(f"🗣️ You said: **{user_input}**")
else:
    user_input = st.text_input("Or type here:")

# Chat history stored in session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "You are an Amharic tutor. Reply only in Amharic. Help the learner with grammar gently and give one new word each time."}
    ]

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.spinner("Thinking..."):
        response = openai.chat.completions.create(
            model="gpt-4",
            messages=st.session_state.messages
        )
    reply = response.choices[0].message.content
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.markdown(f"**AI (Amharic):** {reply}")

    # Convert reply text to speech using gTTS
    tts = gTTS(text=reply, lang='am')
    tts.save("audio/reply.mp3")

    # Convert MP3 to WAV for playback
    sound = AudioSegment.from_mp3("audio/reply.mp3")
    sound.export("audio/reply.wav", format="wav")

    # Play the audio reply
    audio_file = open("audio/reply.wav", "rb")
    st.audio(audio_file.read(), format="audio/wav")
