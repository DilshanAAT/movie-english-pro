import streamlit as st
import pysrt
import re
from google import genai

# --- 1. EXECUTIVE STYLING (WHITE BACKGROUNDS & BALANCED FONTS) ---
st.set_page_config(page_title="Movie English Pro", layout="centered")

st.markdown("""
    <style>
    /* Global Reset to White */
    html, body, [class*="css"], .stMarkdown, p {
        font-family: 'Calibri', 'Segoe UI', sans-serif !important;
        background-color: #ffffff !important;
        color: #333333 !important;
    }

    .block-container {
        padding-top: 5rem !important;
    }

    /* TITLE: Balanced Executive Size (56px) */
    .app-title {
        font-family: 'Calibri', sans-serif !important;
        font-size: 56px !important; 
        color: #005ea8 !important;
        text-align: center !important;
        margin-bottom: 20px !important;
        font-weight: 900 !important;
        text-transform: uppercase !important;
    }
    
    /* INTRO: Justified (19px) */
    .app-intro {
        font-family: 'Calibri', sans-serif !important;
        font-size: 19px !important;
        text-align: justify !important;
        color: #444 !important;
        margin-bottom: 40px !important;
        line-height: 1.6 !important;
    }

    /* SUB-TOPICS: Michelin Blue (28px) */
    .sub-topic {
        font-family: 'Calibri', sans-serif !important;
        font-size: 28px !important;
        color: #005ea8 !important;
        margin-top: 35px !important;
        margin-bottom: 12px !important;
        font-weight: bold !important;
    }

    /* FORCED WHITE BACKGROUNDS FOR INPUT BOXES */
    .stTextArea textarea, .stFileUploader section, .stTextInput input {
        border: 1px solid #005ea8 !important;
        border-radius: 4px !important;
        background-color: #ffffff !important; /* Force White */
        color: #000000 !important; /* Force Black Text */
    }

    /* BUTTON FIX: Removing internal white highlights */
    .stButton > button {
        background-color: #005ea8 !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 5px !important;
        width: 100%;
        height: 55px;
        font-family: 'Calibri', sans-serif;
        font-size: 20px;
        font-weight: bold;
        margin-top: 30px;
        text-transform: uppercase;
    }

    /* Target the text container inside the button specifically */
    .stButton > button div[data-testid="stMarkdownContainer"] p {
        color: #ffffff !important;
        background-color: transparent !important;
    }

    .footer-text {
        font-style: italic !important;
        font-size: 10px !important;
        color: #bbbbbb !important;
        text-align: center !important;
        margin-top: 60px !important;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 2. LOGIC FUNCTIONS ---
def clean_srt_content(file_content):
    subs = pysrt.from_string(file_content)
    dialogue_list = []
    for sub in subs:
        text = sub.text.strip()
        text = re.sub(r"<.*?>", "", text)
        text = re.sub(r"^[A-Z\s]+:\s*", "", text)
        text = re.sub(r"\[.*?\]", "", text)
        text = text.replace("♪", "").strip()
        if len(text) > 2:
            dialogue_list.append(text)
    return "\n".join(list(dict.fromkeys(dialogue_list)))

# --- 3. MAIN INTERFACE ---

st.markdown('<p class="app-title">MOVIE ENGLISH PRO</p>', unsafe_allow_html=True)

st.markdown("""
<p class="app-intro">
    Master the art of natural conversation. This tool analyzes movie scripts to help you identify 
    the phrases and expressions that native speakers actually use. Whether you are preparing 
    for an office meeting or a casual chat with friends, our AI coach transforms film dialogue 
    into your personal roadmap for English fluency.
</p>
""", unsafe_allow_html=True)

if "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]
else:
    api_key = st.text_input("Gemini API Key", type="password")

st.markdown('<p class="sub-topic">Input source</p>', unsafe_allow_html=True)
uploaded_file = st.file_uploader("Upload subtitle file (.srt)", type=["srt"], label_visibility="collapsed")

if uploaded_file:
    raw_content = uploaded_file.read().decode("utf-8")
    cleaned_text = clean_srt_content(raw_content)
    
    st.markdown('<p class="sub-topic">Dialogue preview</p>', unsafe_allow_html=True)
    st.text_area("Preview", value=cleaned_text, height=250, label_visibility="collapsed")
    
    st.markdown('<p class="sub-topic">Instruction prompt</p>', unsafe_allow_html=True)
    expert_prompt = """You are an expert Native English Coach. 
Analyze the movie dialogue provided and extract exactly 30 useful phrases. 
Categorize them into: 1. Daily Life, 2. Office, 3. Casual, 4. Polite/Formal, 5. Small Talk.
For each: Bold the Phrase, provide a simple Meaning, and one real-world Context Example."""
    user_instructions = st.text_area("Prompt", value=expert_prompt, height=180, label_visibility="collapsed")
    
    if st.button("ACTIVATE NATIVE COACH"):
        if not api_key:
            st.error("API Key required.")
        else:
            try:
                client = genai.Client(api_key=api_key)
                with st.spinner("Decoding language..."):
                    response = client.models.generate_content(
                        model="gemini-3-flash-preview", 
                        contents=f"{user_instructions}\n\nDIALOGUE:\n{cleaned_text}"
                    )
                    st.markdown('<p class="sub-topic">Analysis output</p>', unsafe_allow_html=True)
                    st.markdown(response.text)
            except Exception as e:
                st.error(f"Error: {e}")

st.markdown('<p class="footer-text">Powered by Gemini 3 Flash</p>', unsafe_allow_html=True)
