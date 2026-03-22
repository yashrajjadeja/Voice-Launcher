import subprocess
import speech_recognition as sr
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Voice App Launcher",
    page_icon="🚀",
    layout="centered"
)

# Custom CSS for styling
st.markdown("""
<style>
    .stApp {
        background-color: #0f172a;
        color: #f8fafc;
    }
    .stTextInput > div > div > input {
        background-color: #1e293b;
        color: #f8fafc;
        border: 1px solid #334155;
        border-radius: 0.5rem;
    }
    .stButton > button {
        background-color: #3b82f6;
        color: white;
        border: none;
        border-radius: 0.5rem;
        width: 100%;
        font-weight: 500;
    }
    .stButton > button:hover {
        background-color: #2563eb;
    }
    h1 {
        background: linear-gradient(to right, #60a5fa, #3b82f6);
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
    }
    .mic-btn > button {
        background-color: #10b981 !important;
    }
    .mic-btn > button:hover {
        background-color: #059669 !important;
    }
</style>
""", unsafe_allow_html=True)

# Basic mapping of common app names to executables
APP_MAPPING = {
    'calculator': 'calc',
    'notepad': 'notepad',
    'paint': 'mspaint',
    'word': 'winword',
    'excel': 'excel',
    'powerpoint': 'powerpnt',
    'chrome': 'chrome',
    'edge': 'msedge',
    'browser': 'msedge',
    'explorer': 'explorer',
    'command prompt': 'cmd',
    'terminal': 'wt',
    'settings': 'ms-settings:',
}


def launch_app(app_name: str):
    """Try to launch the given app by name."""
    name = app_name.strip().lower()
    exe_name = APP_MAPPING.get(name, name)
    try:
        subprocess.Popen(f"start {exe_name}", shell=True)
        return True, f"✅ Launched **{app_name}** successfully!"
    except Exception as e:
        return False, f"❌ Failed to launch **{app_name}**. Error: {e}"


def recognize_speech() -> str:
    """Listen to the microphone and return recognized text."""
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
        text = recognizer.recognize_google(audio)
        return text.lower()
    except sr.WaitTimeoutError:
        return "__timeout__"
    except sr.UnknownValueError:
        return "__unknown__"
    except sr.RequestError as e:
        return f"__error__{e}"
    except Exception as e:
        return f"__error__{e}"


# --- Session state for spoken app name ---
if "spoken_name" not in st.session_state:
    st.session_state.spoken_name = ""

# --- UI Layout ---
st.title("🚀 Voice App Launcher")
st.markdown("Click **🎤 Speak** and say an app name — it will **launch automatically!**")

# Mic button — listens and auto-launches immediately
st.markdown('<div class="mic-btn">', unsafe_allow_html=True)
if st.button("🎤 Speak & Launch", use_container_width=True):
    with st.spinner("🎙️ Listening... speak an app name!"):
        result = recognize_speech()

    if result == "__timeout__":
        st.warning("⏱️ No speech detected. Please try again.")
    elif result == "__unknown__":
        st.warning("🤔 Could not understand. Please speak clearly.")
    elif result.startswith("__error__"):
        st.error(f"❌ Microphone error: {result[9:]}")
    else:
        st.session_state.spoken_name = result
        st.info(f"🎤 Heard: **{result}**")
        # Auto-launch immediately after recognition
        success, message = launch_app(result)
        if success:
            st.success(message)
            st.session_state.spoken_name = ""
        else:
            st.error(message)
st.markdown('</div>', unsafe_allow_html=True)

st.markdown("---")
st.markdown("##### Or type manually:")

# Text input — manual fallback
app_name = st.text_input(
    label="App Name",
    placeholder="e.g. calculator, notepad, chrome...",
    label_visibility="collapsed",
    value=st.session_state.spoken_name,
)

if st.button("🚀 Launch App", use_container_width=True):
    if app_name.strip():
        success, message = launch_app(app_name)
        if success:
            st.success(message)
            st.session_state.spoken_name = ""
        else:
            st.error(message)
    else:
        st.warning("⚠️ Please type or speak an app name first.")

# Show supported apps
with st.expander("📋 Supported App Names"):
    cols = st.columns(3)
    for i, name in enumerate(APP_MAPPING.keys()):
        cols[i % 3].markdown(f"• `{name}`")
