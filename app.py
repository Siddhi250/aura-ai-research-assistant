import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
import os
import requests
import PyPDF2
from bs4 import BeautifulSoup
import time

# ======================
# PAGE CONFIG
# ======================

st.set_page_config(
    page_title="AURA AI",
    layout="wide"
)

# ======================
# API
# ======================

load_dotenv()

API_KEY = os.getenv(
    "GEMINI_API_KEY"
)

model = None

if API_KEY:

    try:

        genai.configure(
            api_key=API_KEY
        )

        model = genai.GenerativeModel(
            "gemini-1.5-flash"
        )

    except:

        model = None

# ======================
# SESSION
# ======================

if "history" not in st.session_state:

    st.session_state.history = []

# ======================
# CSS
# ======================

st.markdown("""

<style>

html,body,[class*="css"]{

font-family:

'-apple-system',
'BlinkMacSystemFont',
sans-serif;

color:white;

}

.stApp{

background:

linear-gradient(

135deg,

#0B0714,

#140A22,

#221133,

#100717

);

}

/* Sidebar */

section[data-testid="stSidebar"]{

background:

rgba(15,10,25,.92);

border-right:

1px solid

rgba(255,255,255,.05);

}

/* Chat history */

.history{

background:

rgba(255,255,255,.04);

padding:14px;

margin-bottom:10px;

border-radius:18px;

}

/* Title */

.title{

font-size:58px;

font-weight:800;

letter-spacing:-2px;

margin-top:20px;

}

/* Input */

textarea{

background:

rgba(35,25,55,.92)!important;

color:white!important;

border:

1px solid

rgba(255,255,255,.08)!important;

border-radius:

30px!important;

padding:18px!important;

font-size:18px!important;

}

/* Button */

.stButton button{

background:

linear-gradient(

90deg,

#FF8C52,

#904DFF

);

border:none;

border-radius:30px;

font-weight:700;

height:52px;

color:white;

box-shadow:

0 0 20px

rgba(130,90,255,.3);

}

/* Answer */

.answer{

background:

rgba(30,20,45,.75);

padding:25px;

border-radius:25px;

backdrop-filter:

blur(18px);

margin-top:25px;

border:

1px solid

rgba(255,255,255,.05);

}

</style>

""",

unsafe_allow_html=True

)

# ======================
# SIDEBAR
# ======================

st.sidebar.title(
"Chat History"
)

for item in st.session_state.history:

    st.sidebar.markdown(

    f"""

<div class='history'>

{item["question"][:30]}

</div>

""",

unsafe_allow_html=True

)

# ======================
# TITLE
# ======================

st.markdown(

"""

<div class='title'>

AURA AI

</div>

""",

unsafe_allow_html=True

)

# ======================
# ATTACHMENT
# ======================

uploaded = st.file_uploader(

"",

type=["pdf"],

label_visibility="collapsed"

)

# ======================
# INPUT
# ======================

question = st.text_area(

"",

placeholder="Ask anything...",

height=120,

label_visibility="collapsed"

)

# ======================
# PDF
# ======================

pdf_text = ""

if uploaded:

    pdf = PyPDF2.PdfReader(

    uploaded

    )

    for page in pdf.pages:

        text = page.extract_text()

        if text:

            pdf_text += text

# ======================
# WEBSITE
# ======================

website_text = ""

if question.startswith(

"http"

):

    try:

        response = requests.get(

        question,

        timeout=8,

        headers={

        "User-Agent":

        "Mozilla/5.0"

        }

        )

        soup = BeautifulSoup(

        response.text,

        "html.parser"

        )

        website_text = " ".join(

        [

        p.get_text()

        for p

        in soup.find_all("p")

        ]

        )

    except:

        website_text = ""

# ======================
# AI
# ======================

def get_answer():

    prompt = f"""

Question:

{question}

PDF:

{pdf_text[:3000]}

Website:

{website_text[:3000]}

Give:

1 Brief Summary

2 Detailed Explanation

"""

    if model:

        try:

            result = model.generate_content(

            prompt

            )

            return result.text

        except:

            pass

    return """

Brief Summary:

Demo Mode Active

Detailed Explanation:

Gemini unavailable.

Check API key or quota.

"""

# ======================
# BUTTON
# ======================

if st.button(

"Generate"

):

    if question.strip()=="":

        st.warning(

        "Enter question"

        )

    else:

        with st.spinner(

        "Thinking..."

        ):

            time.sleep(1)

            answer = get_answer()

        st.session_state.history.insert(

        0,

        {

        "question":

        question,

        "answer":

        answer

        }

        )

# ======================
# OUTPUT
# ======================

if st.session_state.history:

    latest = st.session_state.history[0]

    st.markdown(

    f"""

<div class='answer'>

{latest["answer"]}

</div>

""",

unsafe_allow_html=True

)