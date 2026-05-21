"""
👂 EARS — Speech (Azure AI Speech)

What this tab teaches (AI-901 alignment):
─────────────────────────────────────────
• Speech-to-Text (STT): turning audio into text
• Text-to-Speech (TTS): turning text into audio
• Real-time transcription vs batch transcription
• Voice selection and neural voices (just the concept)
• Where Azure AI Speech lives in the service catalog

In ARIA's body, the Ears handle conversation in both directions —
listen to a customer call, talk back over the warehouse loudspeaker.
"""
import time
import streamlit as st

from utils.styles import sense_header, concept_box, SUCCESS
from utils.config import ears_config, is_ears_live


# ─── Mock results ────────────────────────────────────────────────────────
_MOCK_TRANSCRIPTS = [
    {
        "label": "Customer call sample",
        "audio_label": "📞 customer_call_001.wav",
        "text": "Hi, this is Priya from Contoso Logistics. I'm calling "
                "about shipment CON-4471 — it was supposed to arrive "
                "yesterday and the customer is getting nervous. Can you "
                "check where the container is and call me back?",
        "language": "en-US",
        "duration_sec": 14.2,
        "confidence": 0.94,
    },
    {
        "label": "Warehouse intercom sample",
        "audio_label": "📣 warehouse_intercom_007.wav",
        "text": "Forklift to dock seven, forklift to dock seven, we have "
                "a pallet of refrigerated goods that needs to move into "
                "cold storage immediately.",
        "language": "en-US",
        "duration_sec": 9.8,
        "confidence": 0.91,
    },
]

_NEURAL_VOICES = {
    "en-US-AriaNeural":     "Aria — friendly female (US English)",
    "en-US-GuyNeural":      "Guy — calm male (US English)",
    "en-IN-NeerjaNeural":   "Neerja — warm female (Indian English)",
    "hi-IN-SwaraNeural":    "Swara — Hindi female",
    "es-ES-ElviraNeural":   "Elvira — Spanish female",
}


# ─── Live calls ──────────────────────────────────────────────────────────
def _live_transcribe(audio_bytes: bytes) -> dict:
    """
    Quick batch transcription via Azure AI Speech SDK.
    Note: real production code would use the long-form REST API for big
    files — keeping this short for teaching clarity.
    """
    import azure.cognitiveservices.speech as speechsdk
    import tempfile

    cfg = ears_config()
    speech_config = speechsdk.SpeechConfig(
        subscription=cfg["key"], region=cfg["region"]
    )
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(audio_bytes)
        path = f.name

    audio_input = speechsdk.AudioConfig(filename=path)
    recognizer = speechsdk.SpeechRecognizer(
        speech_config=speech_config, audio_config=audio_input
    )
    result = recognizer.recognize_once_async().get()
    return {
        "text": result.text,
        "language": "auto-detected",
        "duration_sec": None,
        "confidence": None,
    }


def _live_synthesize(text: str, voice_name: str) -> bytes:
    """Call Azure AI Speech to turn text into MP3 audio."""
    import azure.cognitiveservices.speech as speechsdk

    cfg = ears_config()
    speech_config = speechsdk.SpeechConfig(
        subscription=cfg["key"], region=cfg["region"]
    )
    speech_config.speech_synthesis_voice_name = voice_name
    speech_config.set_speech_synthesis_output_format(
        speechsdk.SpeechSynthesisOutputFormat.Audio24Khz48KBitRateMonoMp3
    )
    synthesizer = speechsdk.SpeechSynthesizer(
        speech_config=speech_config, audio_config=None
    )
    result = synthesizer.speak_text_async(text).get()
    if result.reason != speechsdk.ResultReason.SynthesizingAudioCompleted:
        raise RuntimeError(f"TTS failed: {result.reason}")
    return result.audio_data


# ─── UI ──────────────────────────────────────────────────────────────────
def render():
    live = is_ears_live()
    sense_header("ears", live)

    concept_box(
        "What you're about to see",
        "ARIA's Ears go both ways. <b>Speech-to-Text</b> turns spoken "
        "audio into text the Brain can reason about. <b>Text-to-Speech</b> "
        "turns text into a natural-sounding voice using a <b>neural "
        "voice</b>. Both run on the same Azure AI Speech service.",
    )

    tab_stt, tab_tts = st.tabs([
        "🎤  Speech-to-Text (listen)",
        "🔊  Text-to-Speech (speak)",
    ])

    # ─── SPEECH-TO-TEXT ───────────────────────────────────────────────
    with tab_stt:
        st.markdown("##### Pick an audio source")
        source = st.radio(
            "Audio source",
            ["Sample: customer call", "Sample: warehouse intercom", "Upload your own"],
            horizontal=True,
            label_visibility="collapsed",
        )

        sample_idx = None
        uploaded_audio = None
        if source.startswith("Sample: customer"):
            sample_idx = 0
        elif source.startswith("Sample: warehouse"):
            sample_idx = 1
        else:
            uploaded_audio = st.file_uploader(
                "Upload an audio file", type=["wav", "mp3", "m4a"]
            )

        if sample_idx is not None:
            sample = _MOCK_TRANSCRIPTS[sample_idx]
            st.info(f"🎧 **{sample['audio_label']}**  ·  "
                    f"~{sample['duration_sec']:.1f}s  ·  {sample['language']}")
        elif uploaded_audio:
            st.audio(uploaded_audio)

        if st.button("🎤 Transcribe with ARIA's Ears", type="primary"):
            with st.spinner("ARIA is listening..."):
                if live and uploaded_audio:
                    try:
                        result = _live_transcribe(uploaded_audio.read())
                    except Exception as e:
                        st.error(f"Speech-to-Text call failed: {e}")
                        result = _MOCK_TRANSCRIPTS[sample_idx or 0]
                else:
                    time.sleep(1.0)
                    result = _MOCK_TRANSCRIPTS[sample_idx or 0]

            st.markdown("##### 📝 Transcript")
            st.success(f"\"{result['text']}\"")
            c1, c2, c3 = st.columns(3)
            c1.metric("Language", result.get("language", "—"))
            c2.metric("Duration",
                      f"{result['duration_sec']:.1f}s" if result.get("duration_sec") else "—")
            c3.metric("Confidence",
                      f"{result['confidence']:.0%}" if result.get("confidence") else "—")

            st.caption(
                "💡 The Brain could now decide what to do with this transcript — "
                "e.g. ask Document Intelligence to look up shipment CON-4471."
            )

    # ─── TEXT-TO-SPEECH ───────────────────────────────────────────────
    with tab_tts:
        st.markdown("##### What should ARIA say?")
        tts_text = st.text_area(
            "Text",
            value="Attention warehouse staff. Shipment CON-4471 has arrived "
                  "at dock three and requires immediate cold-storage handling.",
            height=100,
            label_visibility="collapsed",
        )
        voice = st.selectbox(
            "Neural voice",
            list(_NEURAL_VOICES.keys()),
            format_func=lambda k: _NEURAL_VOICES[k],
        )

        if st.button("🔊 Speak with ARIA's voice", type="primary"):
            with st.spinner("ARIA is generating audio..."):
                if live:
                    try:
                        audio_bytes = _live_synthesize(tts_text, voice)
                        st.audio(audio_bytes, format="audio/mp3")
                        st.success(f"Spoken by **{_NEURAL_VOICES[voice]}**.")
                    except Exception as e:
                        st.error(f"Text-to-Speech call failed: {e}")
                        st.info("In demo mode this would play a pre-generated clip.")
                else:
                    time.sleep(0.9)
                    st.info(
                        f"🎙️ *(Demo mode)* ARIA would now play the message "
                        f"in the voice of **{_NEURAL_VOICES[voice]}**. "
                        f"Add `AZURE_SPEECH_KEY` to `.env` to hear it for real."
                    )

    # ── Code snippet ──
    with st.expander("📝 The code (Azure AI Speech SDK — both directions)"):
        st.code(
            '''import azure.cognitiveservices.speech as speechsdk
import os

speech_config = speechsdk.SpeechConfig(
    subscription = os.getenv("AZURE_SPEECH_KEY"),
    region       = os.getenv("AZURE_SPEECH_REGION"),
)

# ── Speech-to-Text ──
recognizer = speechsdk.SpeechRecognizer(
    speech_config = speech_config,
    audio_config  = speechsdk.AudioConfig(filename="call.wav"),
)
result = recognizer.recognize_once_async().get()
print("Heard:", result.text)

# ── Text-to-Speech ──
speech_config.speech_synthesis_voice_name = "en-IN-NeerjaNeural"
synth = speechsdk.SpeechSynthesizer(speech_config=speech_config)
synth.speak_text_async("Shipment CON-4471 has arrived.").get()
''',
            language="python",
        )

    concept_box(
        "AI-901 takeaway",
        "Expect questions on: <b>Azure AI Speech</b> being the single "
        "service for both STT and TTS, the existence of <b>neural voices</b> "
        "(natural-sounding, gendered, regional), and the difference between "
        "<b>real-time</b> recognition (microphone, short utterances) and "
        "<b>batch</b> transcription (long files via REST API).",
    )
