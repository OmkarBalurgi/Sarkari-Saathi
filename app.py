"""Streamlit web app. Run: streamlit run app.py"""
import hashlib
import os

import streamlit as st
from dotenv import load_dotenv

from sarkari_saathi import SarkariSaathi
from sarkari_saathi.config import DEFAULT_LANGUAGE, LANGUAGES
from sarkari_saathi.speech import synthesize

load_dotenv()

UI = {  # UI text per language. Fallback is English, so adding a language never breaks the app.
    "mr": dict(sub="नोटीस, बिल किंवा फॉर्मचा फोटो काढा.", cam="📷 कॅमेरा", up="🖼 फोटो निवडा",
               go="कागद समजावून सांगा", wait="वाचत आहे…", steps="✅ आता काय करायचे",
               dl="📅 शेवटच्या तारखा", docs="📄 सोबत न्यायची कागदपत्रे", unclear="❓ फोटोत स्पष्ट नाही",
               listen="🔊 ऐका", ask="प्रश्न विचारा", mic="🎤 बोलून विचारा", type="किंवा इथे लिहा…",
               due="भरायची रक्कम", scam="⚠ फसवणुकीचा संशय", verify="पैसे भरण्यापूर्वी कार्यालयात खात्री करा.",
               u={"urgent": "🔴 तातडीचे", "soon": "🟠 लवकर करा", "calm": "🟢 घाई नाही"}),
    "hi": dict(sub="नोटिस, बिल या फॉर्म की फोटो लें।", cam="📷 कैमरा", up="🖼 फोटो चुनें",
               go="दस्तावेज़ समझाइए", wait="पढ़ रहे हैं…", steps="✅ अब क्या करें",
               dl="📅 आखिरी तारीखें", docs="📄 साथ ले जाने वाले दस्तावेज़", unclear="❓ फोटो में साफ़ नहीं",
               listen="🔊 सुनें", ask="सवाल पूछें", mic="🎤 बोलकर पूछें", type="या यहाँ लिखें…",
               due="भुगतान राशि", scam="⚠ धोखाधड़ी का शक", verify="भुगतान से पहले कार्यालय में पुष्टि करें।",
               u={"urgent": "🔴 ज़रूरी", "soon": "🟠 जल्दी करें", "calm": "🟢 जल्दी नहीं"}),
}
EN = dict(sub="Photograph a notice, bill or form.", cam="📷 Camera", up="🖼 Upload", go="Explain this document",
          wait="Reading…", steps="✅ What to do now", dl="📅 Deadlines", docs="📄 Documents to carry",
          unclear="❓ Unclear in the photo", listen="🔊 Listen", ask="Ask a question", mic="🎤 Ask by voice",
          type="Or type here…", due="Amount due", scam="⚠ Possible scam", verify="Verify at the office before paying.",
          u={"urgent": "🔴 Urgent", "soon": "🟠 Soon", "calm": "🟢 No rush"})

st.set_page_config(page_title="Sarkari Saathi", page_icon="📄")
lang = st.sidebar.selectbox("Language / भाषा", list(LANGUAGES), index=list(LANGUAGES).index(DEFAULT_LANGUAGE),
                            format_func=lambda c: LANGUAGES[c].native)
T = UI.get(lang, EN)
st.title("सरकारी साथी · Sarkari Saathi")
st.caption(T["sub"])

key = os.getenv("GEMINI_API_KEY") or st.sidebar.text_input("Gemini API key", type="password")
if not key:
    st.info("Add your Gemini API key in the sidebar (free at aistudio.google.com).")
    st.stop()


@st.cache_resource
def engine(k: str) -> SarkariSaathi:
    return SarkariSaathi(api_key=k)


tab1, tab2 = st.tabs([T["cam"], T["up"]])
src = tab1.camera_input("📷") or tab2.file_uploader("Image", type=["jpg", "jpeg", "png", "webp"])

if src and st.button(T["go"], type="primary"):
    with st.spinner(T["wait"]):
        raw = src.getvalue()
        try:
            res = engine(key).analyse(raw, lang)
        except Exception as e:
            st.error(f"Could not read the document: {e}")
            st.stop()
        st.session_state.update(raw=raw, a=res, hist=[], audio=None, tts=synthesize(res.spoken_script, lang))

a = st.session_state.get("a")
if a:
    box = {"urgent": st.error, "soon": st.warning, "calm": st.success}[a.urgency]
    box(f"**{T['u'][a.urgency]}** — {a.document_type}\n\n{a.summary}"
        + (f"\n\n**{T['due']}: {a.amount_due}**" if a.amount_due else "")
        + (f"\n\n{a.urgency_reason}" if a.urgency_reason else ""))
    if a.scam_risk != "low":
        st.error(f"**{T['scam']}** ({a.scam_risk})\n\n" + "\n".join(f"- {s}" for s in a.scam_signs)
                 + f"\n\n{T['verify']}")
    if a.deadlines:
        st.subheader(T["dl"])
        for d in a.deadlines:
            st.markdown(f"**{d.date}** — {d.what}" + (f"  \n_{d.consequence}_" if d.consequence else ""))
    st.subheader(T["steps"])
    for i, s in enumerate(a.action_steps, 1):
        st.markdown(f"{i}. {s}")
    if a.documents_needed:
        st.subheader(T["docs"])
        for i, s in enumerate(a.documents_needed):
            st.checkbox(s, key=f"doc{i}")
    if a.missing_or_unclear:
        st.subheader(T["unclear"])
        for s in a.missing_or_unclear:
            st.markdown(f"- {s}")
    st.subheader(T["listen"])
    st.audio(st.session_state["tts"], format="audio/mp3")

    st.subheader(T["ask"])
    for role, msg in st.session_state["hist"]:
        st.chat_message("user" if role == "user" else "assistant").write(msg)
    q = None
    voice = st.audio_input(T["mic"])
    if voice:
        data = voice.getvalue()
        h = hashlib.md5(data).hexdigest()
        if h != st.session_state["audio"]:
            st.session_state["audio"], q = h, data
    typed = st.chat_input(T["type"])
    if typed:
        q = typed
    if q is not None:
        prior = list(st.session_state["hist"])
        try:
            ans = engine(key).ask(st.session_state["raw"], a, q, prior, lang)
        except Exception as e:
            st.error(f"Error: {e}")
            st.stop()
        st.session_state["hist"] += [("user", q if isinstance(q, str) else "🎤"), ("model", ans)]
        st.chat_message("assistant").write(ans)
        st.audio(synthesize(ans, lang), format="audio/mp3", autoplay=True)

st.divider()
st.caption("Sarkari Saathi is an AI helper, not legal advice. Always confirm dates and amounts "
           "with the issuing office. Your photos are sent to Google's Gemini API and are not stored by this app.")
