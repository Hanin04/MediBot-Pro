import os
import re
import tempfile
import streamlit as st
import pandas as pd
import azure.cognitiveservices.speech as speechsdk

# ---------------- Azure Config ----------------
SPEECH_KEY = ""
SPEECH_REGION = "uaenorth"

# ---------------- Page Config ----------------
st.set_page_config(
    page_title="MediBot Pro",
    page_icon="🤖",
    layout="centered"
)

# ---------------- Azure Voice Function ----------------
def safe_filename(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]", "_", name)

def speak_azure(text, lang="en-US", file_tag="audio"):
    if not SPEECH_KEY or SPEECH_KEY == "PUT_YOUR_AZURE_KEY_HERE":
        st.error("حطي Azure Speech Key أول داخل الكود.")
        return None

    voice_name = "ar-SA-ZariyahNeural" if lang == "ar-SA" else "en-US-JennyNeural"

    temp_dir = tempfile.gettempdir()
    output_file = os.path.join(temp_dir, f"{safe_filename(file_tag)}.wav")

    speech_config = speechsdk.SpeechConfig(
        subscription=SPEECH_KEY,
        region=SPEECH_REGION
    )
    speech_config.speech_synthesis_voice_name = voice_name

    audio_config = speechsdk.audio.AudioOutputConfig(filename=output_file)

    synthesizer = speechsdk.SpeechSynthesizer(
        speech_config=speech_config,
        audio_config=audio_config
    )

    result = synthesizer.speak_text_async(text).get()

    if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
        if os.path.exists(output_file):
            return output_file
        return None

    if result.reason == speechsdk.ResultReason.Canceled:
        details = result.cancellation_details
        st.error(f"Azure TTS error: {details.reason}")
        if details.error_details:
            st.error(details.error_details)
    else:
        st.error("صار خطأ في إنشاء الصوت.")

    return None

# ---------------- Styles ----------------
st.markdown("""
<style>
html, body, [class*="css"] {
    font-family: "Segoe UI", sans-serif;
}
.main-title {
    text-align: center;
    font-size: 36px;
    font-weight: 800;
    margin-bottom: 8px;
}
.sub-text {
    text-align: center;
    font-size: 17px;
    color: #555;
    margin-bottom: 18px;
}
.welcome-box {
    padding: 16px;
    border-radius: 18px;
    background: linear-gradient(135deg, #fdf2f8, #eef6ff);
    border: 1px solid #e7dff8;
    margin-bottom: 16px;
}
.case-box {
    padding: 14px;
    border-radius: 16px;
    background-color: #f8fafc;
    margin-bottom: 14px;
    border: 1px solid #e6eaf0;
}
.result-box {
    padding: 14px;
    border-radius: 16px;
    margin-bottom: 14px;
    border: 1px solid #ddd;
}
.low-risk {
    background-color: #eaf8ec;
}
.medium-risk {
    background-color: #fff8e6;
}
.high-risk {
    background-color: #fdecec;
}
</style>
""", unsafe_allow_html=True)

# ---------------- Session State ----------------
if "results" not in st.session_state:
    st.session_state.results = None

if "summary_text" not in st.session_state:
    st.session_state.summary_text = ""

if "audio_file" not in st.session_state:
    st.session_state.audio_file = None

# ---------------- Language Selector ----------------
st.markdown('<div class="main-title">🤖 MediBot Pro</div>', unsafe_allow_html=True)

lang = st.radio(
    "Choose Language / اختر اللغة",
    ["English", "العربية"],
    horizontal=True
)

is_ar = lang == "العربية"

# ---------------- Text Dictionary ----------------
TEXT = {
    "English": {
        "subtitle": "Educational System for Simple Heart Muscle Check",
        "welcome_1": "Welcome to MediBot 💖",
        "welcome_2": "Let’s understand the heart in a simple and friendly way.",
        "intro_info": "This project helps students understand simple warning signs that may suggest the heart muscle is not working strongly.",
        "hear_intro": "🗣️ Hear Intro",
        "intro_voice": "Hello, I am MediBot. I will help you understand simple signs of a weak heart muscle in an easy way.",
        "case1": "Case 1",
        "case2": "Case 2",
        "case3": "Case 3",
        "tired": "Feeling very tired",
        "breathing": "Trouble breathing",
        "heartbeat": "Fast heartbeat",
        "chest": "Chest discomfort",
        "swelling": "Swelling in legs or feet",
        "walking": "Gets tired quickly while walking",
        "check_result": "General check result",
        "check_options": ["Normal", "Needs attention", "Serious problem"],
        "analyze": "🔍 Analyze Cases",
        "speak_all": "🔊 Speak All Results",
        "reset": "🔄 Reset All",
        "summary_title": "📊 Results Summary",
        "details_title": "🩺 Case Details",
        "final_summary": "📌 Final Summary",
        "warning_first": "Please analyze the cases first.",
        "done_success": "Analysis completed successfully.",
        "symptoms_col": "Symptoms",
        "risk_col": "Risk Level",
        "score_col": "Score",
        "advice_col": "Advice",
        "case_col": "Case",
        "why": "Why?",
        "symptoms_label": "Symptoms",
        "risk_label": "Risk Level",
        "score_label": "Score",
        "advice_label": "Advice",
        "message_label": "Message",
        "no_symptoms": "no clear symptoms",
        "no_reasons": "No clear warning signs were found.",
        "summary_voice_start": "I will now read each case with the symptoms and the advice.",
        "footer": "Disclaimer: This is an educational project for students and not a real medical diagnostic tool.",
        "speak_case": "🔊 Speak This Case",
        "interactive_low": "Everything looks okay.",
        "interactive_med": "Let’s pay a little attention here.",
        "interactive_high": "There are signs that need attention.",
        "summary_template": "Analysis completed. There are {high} high risk cases, {medium} medium risk cases, and {low} low risk cases.",
        "low_status": "Low Risk",
        "medium_status": "Medium Risk",
        "high_status": "High Risk",
        "low_advice": "Keep watching the symptoms and follow healthy habits.",
        "medium_advice": "It would be a good idea to visit a doctor for a check-up.",
        "high_advice": "It is better to visit a doctor soon."
    },
    "العربية": {
        "subtitle": "نظام تعليمي مبسط لفهم علامات ضعف عضلة القلب",
        "welcome_1": "هلا في ميدي بوت 💖",
        "welcome_2": "خلّينا نفهم القلب بطريقة سهلة ولطيفة.",
        "intro_info": "هذا المشروع يساعد الطالبات على فهم العلامات البسيطة اللي ممكن تدل على ضعف عضلة القلب.",
        "hear_intro": "🗣️ استمع للمقدمة",
        "intro_voice": "هَلّا، أنا ميدي بووت. سأقوم بِِمساعدتك لِفهم أعراض القلب بطريقة سهلة وبسيطة.",
        "case1": "الحالة 1",
        "case2": "الحالة 2",
        "case3": "الحالة 3",
        "tired": "تعب شديد",
        "breathing": "صعوبة في التنفس",
        "heartbeat": "نبضات سريعة",
        "chest": "انزعاج في الصدر",
        "swelling": "تورم في الساقين أو القدمين",
        "walking": "تعب سريع وقت المشي",
        "check_result": "نتيجة الفحص العام",
        "check_options": ["طبيعي", "يحتاج متابعة", "مشكلة واضحة"],
        "analyze": "🔍 تحليل الحالات",
        "speak_all": "🔊 قراءة كل النتائج",
        "reset": "🔄 إعادة التعيين",
        "summary_title": "📊 ملخص النتائج",
        "details_title": "🩺 تفاصيل الحالات",
        "final_summary": "📌 الخلاصة النهائية",
        "warning_first": "حللي الحالات أولًا.",
        "done_success": "تم تحليل الحالات بنجاح.",
        "symptoms_col": "الأعراض",
        "risk_col": "مستوى الخطورة",
        "score_col": "الدرجة",
        "advice_col": "النصيحة",
        "case_col": "الحالة",
        "why": "السبب",
        "symptoms_label": "الأعراض",
        "risk_label": "مستوى الخطورة",
        "score_label": "الدرجة",
        "advice_label": "النصيحة",
        "message_label": "رسالة تفاعلية",
        "no_symptoms": "ما فيه أعراض واضحة",
        "no_reasons": "ما فيه علامات واضحة مقلقة.",
        "summary_voice_start": "الآن بِقْرَا لكم كُلّ حَالَة مَعَ الأَعْراض وَالنَّصيحَة.",
        "footer": "تنبيه: هذا مشروع تعليمي للطالبات، وليس أداة تشخيص طبي حقيقية.",
        "speak_case": "🔊 قراءة هذه الحالة",
        "interactive_low": "الأُمور تِبْدو مُطْمَئِنَّة.",
        "interactive_med": "خَلّينا نِنْتَبِه شُوَي.",
        "interactive_high": "فِيه مُؤَشِّرات تَحْتاج اِنْتِباه.",
        "summary_template": "تَمَّ التَّحليل. فِيه {high} حَالَات خُطورَتُها مُرْتَفِعَةَ، وَ{medium} حَالَات خُطورَتُها مُتَوَسِّطَةَ، وَ{low} حَالَات خُطورَتُها مُنْخَفِضَةَ.",
        "low_status": "منخفضة",
        "medium_status": "متوسطة",
        "high_status": "مرتفعة",
        "low_advice": "تابعي الأعراض واهتمي بالعادات الصحية.",
        "medium_advice": "الأفضل تِعمَلين فحص عند الطبيب.",
        "high_advice": "الأفضل إنك تِراجعين عند الطبيب قريباً."
    }
}

T = TEXT[lang]

# ---------------- RTL for Arabic ----------------
if is_ar:
    st.markdown("""
    <style>
    html, body, [class*="css"] {
        direction: rtl;
        text-align: right;
    }
    </style>
    """, unsafe_allow_html=True)

# ---------------- Header ----------------
st.markdown(
    f'<div class="sub-text">{T["subtitle"]}</div>',
    unsafe_allow_html=True
)

st.markdown(
    f'<div class="welcome-box"><strong>{T["welcome_1"]}</strong><br>{T["welcome_2"]}</div>',
    unsafe_allow_html=True
)

st.info(T["intro_info"])

# ---------------- Intro Button ----------------
if st.button(T["hear_intro"], use_container_width=True):
    st.session_state.audio_file = speak_azure(
        T["intro_voice"],
        lang="ar-SA" if is_ar else "en-US",
        file_tag=f"intro_{lang}"
    )

if st.session_state.audio_file:
    st.audio(st.session_state.audio_file)

st.divider()

# ---------------- Case Input Function ----------------
def muscle_case(label, idx):
    st.markdown('<div class="case-box">', unsafe_allow_html=True)
    st.subheader(label)

    tired = st.checkbox(T["tired"], key=f"tired_{idx}")
    breathing = st.checkbox(T["breathing"], key=f"breathing_{idx}")
    heartbeat = st.checkbox(T["heartbeat"], key=f"heartbeat_{idx}")
    chest = st.checkbox(T["chest"], key=f"chest_{idx}")
    swelling = st.checkbox(T["swelling"], key=f"swelling_{idx}")
    walking = st.checkbox(T["walking"], key=f"walking_{idx}")

    check_result = st.selectbox(
        T["check_result"],
        T["check_options"],
        key=f"check_{idx}"
    )

    st.markdown("</div>", unsafe_allow_html=True)

    return {
        "tired": tired,
        "breathing": breathing,
        "heartbeat": heartbeat,
        "chest": chest,
        "swelling": swelling,
        "walking": walking,
        "check_result": check_result
    }

# ---------------- Tabs ----------------
tabs = st.tabs([T["case1"], T["case2"], T["case3"]])
cases = []

with tabs[0]:
    cases.append(muscle_case(T["case1"], 1))
with tabs[1]:
    cases.append(muscle_case(T["case2"], 2))
with tabs[2]:
    cases.append(muscle_case(T["case3"], 3))

st.divider()

# ---------------- Buttons ----------------
col1, col2 = st.columns(2)

with col1:
    analyze_btn = st.button(T["analyze"], use_container_width=True)

with col2:
    speak_btn = st.button(T["speak_all"], use_container_width=True)

reset_btn = st.button(T["reset"], use_container_width=True)

# ---------------- Reset ----------------
if reset_btn:
    st.session_state.results = None
    st.session_state.summary_text = ""
    st.session_state.audio_file = None
    st.rerun()

# ---------------- Analysis ----------------
if analyze_btn:
    results = []

    for i, c in enumerate(cases, 1):
        score = 0
        reasons = []
        symptoms = []

        if is_ar:
            if c["tired"]:
                score += 1
                reasons.append("فيه تعب شديد.")
                symptoms.append("تعب شديد")

            if c["breathing"]:
                score += 2
                reasons.append("فيه صعوبة في التنفس.")
                symptoms.append("صعوبة في التنفس")

            if c["heartbeat"]:
                score += 1
                reasons.append("فيه نبضات سريعة.")
                symptoms.append("نبضات سريعة")

            if c["chest"]:
                score += 1
                reasons.append("فيه انزعاج في الصدر.")
                symptoms.append("انزعاج في الصدر")

            if c["swelling"]:
                score += 2
                reasons.append("فيه تورم في الساقين أو القدمين.")
                symptoms.append("تورم في الساقين أو القدمين")

            if c["walking"]:
                score += 2
                reasons.append("فيه تعب سريع وقت المشي.")
                symptoms.append("تعب سريع وقت المشي")

            if c["check_result"] == "يحتاج متابعة":
                score += 2
                reasons.append("نتيجة الفحص تحتاج متابعة.")
                symptoms.append("نتيجة الفحص تحتاج متابعة")

            elif c["check_result"] == "مشكلة واضحة":
                score += 3
                reasons.append("نتيجة الفحص فيها مشكلة واضحة.")
                symptoms.append("مشكلة واضحة في الفحص")

            if score <= 2:
                status = T["low_status"]
                advice = T["low_advice"]
                risk_class = "low-risk"
                mood = T["interactive_low"]
            elif score <= 5:
                status = T["medium_status"]
                advice = T["medium_advice"]
                risk_class = "medium-risk"
                mood = T["interactive_med"]
            else:
                status = T["high_status"]
                advice = T["high_advice"]
                risk_class = "high-risk"
                mood = T["interactive_high"]

        else:
            if c["tired"]:
                score += 1
                reasons.append("The person feels very tired.")
                symptoms.append("feeling very tired")

            if c["breathing"]:
                score += 2
                reasons.append("The person has trouble breathing.")
                symptoms.append("trouble breathing")

            if c["heartbeat"]:
                score += 1
                reasons.append("The heartbeat is fast.")
                symptoms.append("fast heartbeat")

            if c["chest"]:
                score += 1
                reasons.append("There is chest discomfort.")
                symptoms.append("chest discomfort")

            if c["swelling"]:
                score += 2
                reasons.append("There is swelling in the legs or feet.")
                symptoms.append("swelling in legs or feet")

            if c["walking"]:
                score += 2
                reasons.append("The person gets tired quickly while walking.")
                symptoms.append("gets tired quickly while walking")

            if c["check_result"] == "Needs attention":
                score += 2
                reasons.append("The general check result needs attention.")
                symptoms.append("general check needs attention")

            elif c["check_result"] == "Serious problem":
                score += 3
                reasons.append("The general check result shows a serious problem.")
                symptoms.append("serious general check result")

            if score <= 2:
                status = T["low_status"]
                advice = T["low_advice"]
                risk_class = "low-risk"
                mood = T["interactive_low"]
            elif score <= 5:
                status = T["medium_status"]
                advice = T["medium_advice"]
                risk_class = "medium-risk"
                mood = T["interactive_med"]
            else:
                status = T["high_status"]
                advice = T["high_advice"]
                risk_class = "high-risk"
                mood = T["interactive_high"]

        if not reasons:
            reasons.append(T["no_reasons"])

        symptoms_text = T["no_symptoms"] if not symptoms else ("، ".join(symptoms) if is_ar else ", ".join(symptoms))

        results.append({
            "Case": f"الحالة {i}" if is_ar else f"Case {i}",
            "Status": status,
            "Score": score,
            "Reasons": reasons,
            "Symptoms": symptoms_text,
            "Advice": advice,
            "RiskClass": risk_class,
            "Mood": mood
        })

    high_count = sum(1 for r in results if r["Status"] == T["high_status"])
    medium_count = sum(1 for r in results if r["Status"] == T["medium_status"])
    low_count = sum(1 for r in results if r["Status"] == T["low_status"])

    summary_text = T["summary_template"].format(
        high=high_count,
        medium=medium_count,
        low=low_count
    )

    st.session_state.results = results
    st.session_state.summary_text = summary_text

# ---------------- Speak All ----------------
if speak_btn:
    if st.session_state.results is None:
        st.warning(T["warning_first"])
    else:
        lines = [st.session_state.summary_text, T["summary_voice_start"]]

        for r in st.session_state.results:
            if is_ar:
                lines.append(
                    f"{r['Case']}. "
                    f"فِيها: {r['Symptoms']}. "
                    f"الخُطورَة: {r['Status']}. "
                    f"{r['Mood']}. "
                    f"والنَّصيحَة: {r['Advice']}"
                )
            else:
                lines.append(
                    f"{r['Case']} has these symptoms: {r['Symptoms']}. "
                    f"The risk level is {r['Status']}. "
                    f"{r['Mood']}. "
                    f"Advice: {r['Advice']}"
                )

        full_text = " ".join(lines)
        st.session_state.audio_file = speak_azure(
            full_text,
            lang="ar-SA" if is_ar else "en-US",
            file_tag=f"all_results_{lang}"
        )

# ---------------- Show Results ----------------
if st.session_state.results is not None:
    st.success(T["done_success"])

    st.subheader(T["summary_title"])

    summary_df = pd.DataFrame([{
        T["case_col"]: r["Case"],
        T["symptoms_col"]: r["Symptoms"],
        T["risk_col"]: r["Status"],
        T["score_col"]: r["Score"],
        T["advice_col"]: r["Advice"]
    } for r in st.session_state.results])

    st.dataframe(summary_df, use_container_width=True)

    st.subheader(T["details_title"])

    for idx, r in enumerate(st.session_state.results, start=1):
        st.markdown(
            f'<div class="result-box {r["RiskClass"]}">',
            unsafe_allow_html=True
        )
        st.markdown(f"### {r['Case']}")
        st.write(f"**{T['symptoms_label']}:** {r['Symptoms']}")
        st.write(f"**{T['risk_label']}:** {r['Status']}")
        st.write(f"**{T['score_label']}:** {r['Score']}")
        st.write(f"**{T['advice_label']}:** {r['Advice']}")
        st.info(r["Mood"])
        st.write(f"**{T['why']}:**")
        for reason in r["Reasons"]:
            st.write(f"- {reason}")

        speak_key = f"speak_case_{idx}_{lang}"
        if st.button(f"{T['speak_case']} {idx}", key=speak_key, use_container_width=True):
            if is_ar:
                case_text = (
                    f"{r['Case']}. "
                    f"فِيها: {r['Symptoms']}. "
                    f"الخُطورَة: {r['Status']}. "
                    f"{r['Mood']}. "
                    f"والنَّصيحَة: {r['Advice']}"
                )
            else:
                case_text = (
                    f"{r['Case']} has these symptoms: {r['Symptoms']}. "
                    f"The risk level is {r['Status']}. "
                    f"{r['Mood']}. "
                    f"Advice: {r['Advice']}"
                )

            st.session_state.audio_file = speak_azure(
                case_text,
                lang="ar-SA" if is_ar else "en-US",
                file_tag=f"case_{idx}_{lang}"
            )

        st.markdown("</div>", unsafe_allow_html=True)

    st.subheader(T["final_summary"])
    st.write(st.session_state.summary_text)

# ---------------- Audio Player ----------------
if st.session_state.audio_file and os.path.exists(st.session_state.audio_file):
    st.subheader("🔊 Audio")
    st.audio(st.session_state.audio_file)

# ---------------- Footer ----------------
st.caption(T["footer"])