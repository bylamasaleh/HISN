import base64
import gzip
import html
import json
import os
import re
import shutil
import urllib.request

import joblib
import streamlit as st

from features import extract_features, analyze_message, is_trusted, explain_url


PROJECT_NAME = "حصن"
STUDENT_NAME = "عبدالله صالح الشهراني"
UNIVERSITY = "كلية الخليج — قسم الأمن السيبراني"
MODEL_URL = "https://github.com/bylamasaleh/HISN/releases/download/v1.0/model.joblib.gz"

st.set_page_config(
    page_title=f"{PROJECT_NAME} | كاشف التصيّد",
    page_icon="🛡️",
    layout="centered",
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600&family=Reem+Kufi:wght@600;700&display=swap');

@property --p{syntax:'<percentage>';inherits:false;initial-value:0%;}
:root{--ink:#12213a;--steel:#5b6b84;--line:#d9dee7;--paper:#f3f5f8;}
html,body,.stApp{direction:rtl;background:var(--paper);color:var(--ink);}
.stApp,.stApp p,.stApp li,.stApp label,.stApp textarea,.stApp input,.stApp button{font-family:'IBM Plex Sans Arabic',sans-serif !important;}
.block-container{max-width:760px;padding-top:2.2rem;}
[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="stStatusWidget"],#MainMenu,footer{display:none !important;}
.mast{display:flex;align-items:center;gap:14px;padding-bottom:18px;border-bottom:1px solid var(--line);margin-bottom:24px;}
.mast .mark{width:48px;height:48px;border-radius:14px;background:var(--ink);display:grid;place-items:center;font-size:26px;flex:none;}
.mast .name{font-family:'Reem Kufi',sans-serif;font-size:34px;font-weight:700;line-height:1;}
.mast .tag{color:var(--steel);font-size:15px;margin-top:6px;}
.ask{font-size:21px;font-weight:600;margin:0 0 10px;}
.hint{color:var(--steel);font-size:14px;margin:14px 0 4px;}
.stTextArea [data-baseweb="textarea"]{background:#fff;border:2px solid var(--ink);border-radius:14px;}
.stTextArea textarea{font-size:17px;padding:14px;}
.stButton button[kind="primary"]{background:var(--ink) !important;border:none !important;color:#fff !important;border-radius:12px;font-weight:600;padding:.5rem 2rem;}
.stButton button[kind="secondary"]{background:transparent !important;border:1px solid var(--line) !important;color:var(--steel) !important;border-radius:999px;font-size:14px;}
.stButton button[kind="secondary"]:hover{border-color:var(--ink) !important;color:var(--ink) !important;}
.report{display:flex;background:#fff;border:1px solid var(--line);border-radius:18px;margin-top:22px;overflow:hidden;}
.seal{flex:0 0 250px;padding:26px 18px;text-align:center;border-left:1px solid var(--line);}
.ring{--p:0%;width:150px;height:150px;border-radius:50%;margin:0 auto;display:grid;place-items:center;background:conic-gradient(var(--c) var(--p),#e6eaf0 0);animation:grow 1.1s cubic-bezier(.2,.7,.2,1) forwards;}
.ring i{width:116px;height:116px;border-radius:50%;background:#fff;display:grid;place-items:center;font-style:normal;font-family:'Reem Kufi',sans-serif;font-size:36px;font-weight:700;}
@keyframes grow{to{--p:var(--t);}}
@media (prefers-reduced-motion:reduce){.ring{animation:none;--p:var(--t);}}
.seal .word{font-family:'Reem Kufi',sans-serif;font-size:40px;font-weight:700;line-height:1.1;margin-top:14px;}
.seal .note{color:var(--steel);font-size:14px;margin-top:8px;line-height:1.7;}
.evi{flex:1;padding:22px 24px;min-width:0;}
.evi h4{margin:0 0 8px;font-size:17px;}
.ev{display:flex;gap:12px;padding:10px 0;border-top:1px solid var(--line);}
.ev .dot{width:10px;height:10px;border-radius:50%;margin-top:8px;flex:none;background:#cfd6e1;}
.ev.hit .dot{background:#c0352b;}
.ev b{font-weight:600;font-size:15.5px;display:block;}
.ev small{color:var(--steel);font-size:13.5px;line-height:1.6;display:block;}
.ev.ok b{color:var(--steel);font-weight:500;}
.ev bdi{direction:ltr;unicode-bidi:isolate;word-break:break-all;}
@media (max-width:640px){.report{flex-direction:column;}.seal{border-left:none;border-bottom:1px solid var(--line);flex-basis:auto;}}
.hero{padding:30px 0 6px;}
.hero .h{font-family:'IBM Plex Sans Arabic',sans-serif;font-size:clamp(30px,6vw,44px);line-height:1.4;margin:0 0 14px;font-weight:700;text-align:right;}
.hero p{font-size:17px;line-height:1.9;color:var(--steel);max-width:600px;margin:0 0 22px;text-align:right;}
.sec{font-family:'IBM Plex Sans Arabic',sans-serif;font-size:22px;font-weight:700;margin:36px 0 12px;text-align:right;}
.steps{display:flex;gap:14px;}
.step{flex:1;background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px 18px;}
.step .n{font-family:'Reem Kufi',sans-serif;font-size:28px;line-height:1;}
.step b{display:block;margin:8px 0 4px;font-size:16px;}
.step span{color:var(--steel);font-size:14.5px;line-height:1.7;}
.chips{display:flex;flex-wrap:wrap;gap:8px;}
.chip{border:1px solid var(--line);background:#fff;border-radius:999px;padding:7px 16px;font-size:14.5px;}
.acc{color:var(--steel);font-size:15px;margin:14px 0 0;}
@media (max-width:640px){.steps{flex-direction:column;}}
[data-testid="stImage"]{display:flex;justify-content:flex-start;}
.brand{font-family:'Reem Kufi',sans-serif;font-size:58px;font-weight:700;text-align:center;line-height:1;padding-top:34px;}
.hero .h,.hero p{text-align:center !important;}
.hero p{margin:0 auto 22px !important;}
.sec,.acc,.step{text-align:center !important;}
.chips{justify-content:center;}
.team{text-align:center;line-height:2;margin-top:26px;}
.team span{color:var(--steel);font-size:14px;}
.tmast{text-align:center;padding-bottom:18px;border-bottom:1px solid var(--line);margin-bottom:24px;}
.tmast .name{font-family:'Reem Kufi',sans-serif;font-size:48px;font-weight:700;line-height:1.2;margin-top:10px;}
.tmast .tag{color:var(--steel);font-size:15px;margin-top:6px;}
.ask,.hint,.foot{text-align:center !important;}
.foot{color:var(--steel);font-size:14px;margin-top:18px;}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


@st.cache_resource
def load_model():
    model_path = "model.joblib"
    compressed_path = "model.joblib.gz"

    if not os.path.exists(model_path):
        if not os.path.exists(compressed_path):
            with st.spinner("جاري تحميل نموذج الذكاء الاصطناعي..."):
                urllib.request.urlretrieve(MODEL_URL, compressed_path)

        with gzip.open(compressed_path, "rb") as source:
            with open(model_path, "wb") as target:
                shutil.copyfileobj(source, target)

    return joblib.load(model_path)


def predict_url(model, url):
    if is_trusted(url):
        return 0.02
    return float(model.predict_proba([extract_features(url)])[0][1])


VERDICTS = [
    (0.7, "تصيّد محتمل", "#c0352b", "لا تفتح الرابط ولا تدخل أي بيانات."),
    (0.4, "مشبوه", "#c9741a", "تحقق من المصدر قبل أي خطوة."),
    (0.0, "آمن", "#1d7a52", "لم نرصد مؤشرات خطر، لكن ابقَ حذراً."),
]


def verdict(probability):
    for threshold, word, color, note in VERDICTS:
        if probability >= threshold:
            return word, color, note
    return VERDICTS[-1][1:]


def analyze(model, query):
    query = query.strip()
    escape = html.escape

    if not re.search(r"\s", query):
        probability = predict_url(model, query)
        evidence = []

        if is_trusted(query):
            evidence.append(
                ("دومين تعليمي أو حكومي موثوق", False, "حُكم هنا بالقواعد وليس بالنموذج.")
            )

        evidence += [
            (label, hit, escape(reason) if hit else "لم يُرصد")
            for label, hit, reason in explain_url(query)
        ]
        return probability, evidence

    hits, urls = analyze_message(query)
    probabilities = {url: predict_url(model, url) for url in urls}
    url_probability = max(probabilities.values(), default=0.0)
    text_score = min(len(hits) / 4, 1.0)

    if urls:
        final_probability = max(
            url_probability,
            0.6 * text_score + 0.4 * url_probability,
        )
    else:
        final_probability = text_score * 0.8

    evidence = [
        (escape(hit), True, "رُصد في نص الرسالة")
        for hit in hits
    ]

    for url, probability in probabilities.items():
        evidence.append(
            (
                f"رابط في الرسالة: <bdi>{escape(url)}</bdi>",
                probability >= 0.4,
                f"درجة خطورته {probability * 100:.0f}%",
            )
        )

    if probabilities:
        worst_url = max(probabilities, key=probabilities.get)
        evidence += [
            (label, True, escape(reason))
            for label, hit, reason in explain_url(worst_url)
            if hit
        ]

    if not evidence:
        evidence = [
            ("لم نرصد إشارات احتيال في النص", False, "الحكم مبني على النص فقط.")
        ]
    elif not urls:
        evidence.append(
            ("لا توجد روابط في الرسالة", False, "الحكم مبني على النص فقط.")
        )

    return final_probability, evidence


def report_html(probability, evidence):
    percentage = round(probability * 100)
    word, color, note = verdict(probability)
    rows = ""

    for label, hit, reason in sorted(evidence, key=lambda item: not item[1])[:8]:
        status_class = "hit" if hit else "ok"
        rows += (
            f'<div class="ev {status_class}">'
            f'<span class="dot"></span><div><b>{label}</b>'
            f'<small>{reason}</small></div></div>'
        )

    return (
        f'<div class="report"><div class="seal">'
        f'<div class="ring" style="--c:{color};--t:{percentage}%">'
        f'<i>{percentage}%</i></div>'
        f'<div class="word" style="color:{color}">{word}</div>'
        f'<div class="note">{note}</div></div>'
        f'<div class="evi"><h4>ما رصده الفحص</h4>{rows}</div></div>'
    )


EXAMPLES = {
    "رابط بنك مزيف": "http://secure-login-alrajhi-bank.xyz/verify/account.php?id=839201",
    "رسالة أبشر مزيفة": (
        "أبشر: تم رصد مخالفة مرورية عليك، سيتم إيقاف خدماتك خلال 24 ساعة. "
        "ادخل عبر الرابط وأدخل رقم الهوية: "
        "http://absher-gov-pay.top/traffic/pay"
    ),
    "رابط سليم": "https://www.wikipedia.org/wiki/Cyber_security",
}


def use_example(value):
    st.session_state["q"] = value
    st.session_state["run"] = True


def arm():
    st.session_state["run"] = True


def logo_img(width):
    if not os.path.exists("logo.png"):
        return ""

    with open("logo.png", "rb") as image_file:
        encoded_image = base64.b64encode(image_file.read()).decode()

    return (
        f'<img src="data:image/png;base64,{encoded_image}" '
        f'style="width:{width}px;display:block;margin:0 auto;">'
    )


def go(name):
    st.session_state["page"] = name


try:
    model = load_model()
except Exception as error:
    st.error(f"تعذر تحميل النموذج: {error}")
    st.stop()

metrics = None
if os.path.exists("metrics.json"):
    with open("metrics.json", "r", encoding="utf-8") as metrics_file:
        metrics = json.load(metrics_file)


def home():
    first_column, second_column, third_column = st.columns([1, 1, 1])

    if os.path.exists("logo.png"):
        first_column.image("logo.png", width=170)

    second_column.markdown(
        f'<div class="brand">{PROJECT_NAME}</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="hero">
            <div class="h">قبل ما تضغط على الرابط، تأكد منه</div>
            <p>{PROJECT_NAME} أداة تفحص الروابط والرسائل المشبوهة وتخبرك إن كانت تصيّداً احتيالياً، وتشرح لك سبب الحكم بدل ما تعطيك نتيجة مجردة.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    first_button, second_button, third_button = st.columns([1, 1, 1])
    second_button.button(
        "ابدأ الفحص",
        type="primary",
        use_container_width=True,
        on_click=go,
        args=("tool",),
    )

    if metrics:
        st.markdown(
            f'<p class="acc">دقة النموذج على بيانات الاختبار: '
            f'{metrics["accuracy"] * 100:.1f}%</p>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="sec">كيف تعمل الأداة</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="steps">
            <div class="step"><div class="n">1</div><b>تلصق المحتوى</b><span>رابطاً أو رسالة وصلتك من جهة تظن أنها بنك أو جهة حكومية أو شركة توصيل.</span></div>
            <div class="step"><div class="n">2</div><b>نحلله</b><span>نموذج تعلم آلة يفحص خصائص الرابط، وقواعد عربية تفحص لغة الرسالة.</span></div>
            <div class="step"><div class="n">3</div><b>تشوف الحكم وأدلته</b><span>درجة خطورة، وقائمة بالمؤشرات اللي بُني عليها الحكم.</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sec">وش تكشف الأداة</div>', unsafe_allow_html=True)
    chips = [
        "انتحال البنوك",
        "انتحال أبشر والجهات الحكومية",
        "رسوم توصيل وهمية",
        "جوائز ومبالغ مستردة وهمية",
        "روابط مختصرة تخفي الوجهة",
        "مواقع تقلّد مواقع معروفة",
    ]
    st.markdown(
        '<div class="chips">'
        + "".join(f'<span class="chip">{chip}</span>' for chip in chips)
        + "</div>",
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sec">عن المشروع</div>', unsafe_allow_html=True)

    with st.expander("أداء النموذج"):
        if metrics:
            column1, column2, column3, column4 = st.columns(4)
            column1.metric("Accuracy", f"{metrics['accuracy'] * 100:.1f}%")
            column2.metric("Precision", f"{metrics['precision'] * 100:.1f}%")
            column3.metric("Recall", f"{metrics['recall'] * 100:.1f}%")
            column4.metric("F1", f"{metrics['f1'] * 100:.1f}%")

        for image_name in ("confusion_matrix.png", "feature_importance.png"):
            if os.path.exists(image_name):
                st.image(image_name)

    st.markdown(
        f"""
        <div class="team">
            <b>إعداد الطالب:</b> {html.escape(STUDENT_NAME)}<br>
            <span>{html.escape(UNIVERSITY)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def tool():
    first_column, second_column, third_column = st.columns([1, 3, 1])
    first_column.button(
        "الرئيسية",
        on_click=go,
        args=("home",),
        use_container_width=True,
    )

    st.markdown(
        f"""
        <div class="tmast">
            {logo_img(130)}
            <div class="name">{PROJECT_NAME}</div>
            <div class="tag">تأكد من الرابط أو الرسالة قبل ما تتفاعل معها</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<p class="ask">الصق الرابط أو الرسالة اللي وصلتك</p>',
        unsafe_allow_html=True,
    )

    query = st.text_area(
        "المحتوى",
        key="q",
        height=120,
        label_visibility="collapsed",
        placeholder="مثال: http://secure-login-bank.xyz/verify",
    )

    first_button, second_button, third_button = st.columns([1, 1, 1])
    second_button.button(
        "افحص",
        type="primary",
        use_container_width=True,
        on_click=arm,
    )

    st.markdown('<p class="hint">أو جرّب مثالاً:</p>', unsafe_allow_html=True)
    columns = st.columns(3)

    for column, (label, value) in zip(columns, EXAMPLES.items()):
        column.button(
            label,
            key=f"ex_{label}",
            use_container_width=True,
            on_click=use_example,
            args=(value,),
        )

    if st.session_state.get("run") and query.strip():
        probability, evidence = analyze(model, query)
        st.markdown(
            report_html(probability, evidence),
            unsafe_allow_html=True,
        )

    st.markdown(
        '<p class="foot">الأداة مساعدة وليست بديلاً عن الحذر؛ '
        'لا تدخل بياناتك في روابط غير موثوقة.</p>',
        unsafe_allow_html=True,
    )


if st.session_state.get("page", "home") == "home":
    home()
else:
    tool()
