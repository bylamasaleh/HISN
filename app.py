import base64
import html
import json
import os
import re
import joblib
import streamlit as st
from features import extract_features, analyze_message, is_trusted, explain_url

# ======== عدّلوا هذي القيم ========
PROJECT_NAME = "حصن"
STUDENT_NAME = "اسم الطالب"
SUPERVISOR = "اسم المشرف"
UNIVERSITY = "كلية الخليج — قسم الأمن السيبراني"
# ==================================

st.set_page_config(page_title=f"{PROJECT_NAME} | كاشف التصيّد", page_icon="🛡️", layout="centered")

CSS = """<style>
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
</style>"""
st.markdown(CSS, unsafe_allow_html=True)


@st.cache_resource
def load_model():
    return joblib.load("model.joblib")


def predict_url(model, url):
    if is_trusted(url):
        return 0.02
    return float(model.predict_proba([extract_features(url)])[0][1])


VERDICTS = [
    (0.7, "تصيّد محتمل", "#c0352b", "لا تفتح الرابط ولا تدخل أي بيانات."),
    (0.4, "مشبوه", "#c9741a", "تحقق من المصدر قبل أي خطوة."),
    (0.0, "آمن", "#1d7a52", "لم نرصد مؤشرات خطر، لكن ابقَ حذراً."),
]


def verdict(p):
    for t, w, c, n in VERDICTS:
        if p >= t:
            return w, c, n


def analyze(model, q):
    q = q.strip()
    esc = html.escape
    if not re.search(r"\s", q):  # رابط فقط
        prob = predict_url(model, q)
        ev = []
        if is_trusted(q):
            ev.append(("دومين تعليمي أو حكومي موثوق", False, "حُكم هنا بالقواعد وليس بالنموذج."))
        ev += [(l, h, esc(w) if h else "لم يُرصد") for l, h, w in explain_url(q)]
        return prob, ev
    hits, urls = analyze_message(q)
    probs = {u: predict_url(model, u) for u in urls}
    url_prob = max(probs.values(), default=0.0)
    ts = min(len(hits) / 4, 1.0)
    final = max(url_prob, 0.6 * ts + 0.4 * url_prob) if urls else ts * 0.8
    ev = [(esc(h), True, "رُصد في نص الرسالة") for h in hits]
    for u, p in probs.items():
        ev.append((f"رابط في الرسالة: <bdi>{esc(u)}</bdi>", p >= 0.4, f"درجة خطورته {p*100:.0f}%"))
    if probs:
        worst = max(probs, key=probs.get)
        ev += [(l, True, esc(w)) for l, h, w in explain_url(worst) if h]
    if not ev:
        ev = [("لم نرصد إشارات احتيال في النص", False, "الحكم مبني على النص فقط.")]
    elif not urls:
        ev.append(("لا توجد روابط في الرسالة", False, "الحكم مبني على النص فقط."))
    return final, ev


def report_html(prob, ev):
    pct = round(prob * 100)
    word, color, note = verdict(prob)
    rows = ""
    for label, hit, why in sorted(ev, key=lambda e: not e[1])[:8]:
        rows += f'<div class="ev {"hit" if hit else "ok"}"><span class="dot"></span><div><b>{label}</b><small>{why}</small></div></div>'
    return (f'<div class="report"><div class="seal"><div class="ring" style="--c:{color};--t:{pct}%"><i>{pct}%</i></div>'
            f'<div class="word" style="color:{color}">{word}</div><div class="note">{note}</div></div>'
            f'<div class="evi"><h4>ما رصده الفحص</h4>{rows}</div></div>')


EXAMPLES = {
    "رابط بنك مزيف": "http://secure-login-alrajhi-bank.xyz/verify/account.php?id=839201",
    "رسالة أبشر مزيفة": "أبشر: تم رصد مخالفة مرورية عليك، سيتم إيقاف خدماتك خلال 24 ساعة. ادخل عبر الرابط وأدخل رقم الهوية: http://absher-gov-pay.top/traffic/pay",
    "رابط سليم": "https://www.wikipedia.org/wiki/Cyber_security",
}


def use_example(v):
    st.session_state["q"] = v
    st.session_state["run"] = True


def arm():
    st.session_state["run"] = True


def logo_img(width):
    if not os.path.exists("logo.png"):
        return ""
    b = base64.b64encode(open("logo.png", "rb").read()).decode()
    return f'<img src="data:image/png;base64,{b}" style="width:{width}px;display:block;margin:0 auto;">'


def go(name):
    st.session_state["page"] = name


if not os.path.exists("model.joblib"):
    st.error("النموذج غير موجود. شغّل أولاً: python train.py dataset.csv")
    st.stop()
model = load_model()
metrics = json.load(open("metrics.json")) if os.path.exists("metrics.json") else None


def home():
    h1c, h2c, h3c = st.columns([1, 1, 1])
    if os.path.exists("logo.png"):
        h1c.image("logo.png", width=170)
    h2c.markdown(f'<div class="brand">{PROJECT_NAME}</div>', unsafe_allow_html=True)
    st.markdown(f'''<div class="hero"><div class="h">قبل ما تضغط على الرابط، تأكد منه</div>
<p>{PROJECT_NAME} أداة تفحص الروابط والرسائل المشبوهة وتخبرك إن كانت تصيّداً احتيالياً، وتشرح لك سبب الحكم بدل ما تعطيك نتيجة مجردة.</p></div>''', unsafe_allow_html=True)
    b1, b2, b3 = st.columns([1, 1, 1])
    b2.button("ابدأ الفحص", type="primary", use_container_width=True, on_click=go, args=("tool",))
    if metrics:
        st.markdown(f'<p class="acc">دقة النموذج على بيانات الاختبار: {metrics["accuracy"]*100:.1f}%</p>', unsafe_allow_html=True)

    st.markdown('<div class="sec">كيف تعمل الأداة</div>', unsafe_allow_html=True)
    st.markdown('''<div class="steps">
<div class="step"><div class="n">1</div><b>تلصق المحتوى</b><span>رابطاً أو رسالة وصلتك من جهة تظن أنها بنك أو جهة حكومية أو شركة توصيل.</span></div>
<div class="step"><div class="n">2</div><b>نحلله</b><span>نموذج تعلم آلة يفحص خصائص الرابط، وقواعد عربية تفحص لغة الرسالة.</span></div>
<div class="step"><div class="n">3</div><b>تشوف الحكم وأدلته</b><span>درجة خطورة، وقائمة بالمؤشرات اللي بُني عليها الحكم.</span></div>
</div>''', unsafe_allow_html=True)

    st.markdown('<div class="sec">وش تكشف الأداة</div>', unsafe_allow_html=True)
    chips = ["انتحال البنوك", "انتحال أبشر والجهات الحكومية", "رسوم توصيل وهمية", "جوائز ومبالغ مستردة وهمية",
             "روابط مختصرة تخفي الوجهة", "مواقع تقلّد مواقع معروفة"]
    st.markdown('<div class="chips">' + "".join(f'<span class="chip">{c}</span>' for c in chips) + "</div>", unsafe_allow_html=True)

    st.markdown('<div class="sec">عن المشروع</div>', unsafe_allow_html=True)
    with st.expander("أداء النموذج"):
        if metrics:
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Accuracy", f"{metrics['accuracy']*100:.1f}%")
            c2.metric("Precision", f"{metrics['precision']*100:.1f}%")
            c3.metric("Recall", f"{metrics['recall']*100:.1f}%")
            c4.metric("F1", f"{metrics['f1']*100:.1f}%")
        for img in ("confusion_matrix.png", "feature_importance.png"):
            if os.path.exists(img):
                st.image(img)
    st.markdown(f'<div class="team"><b>إعداد الطالب:</b> {html.escape(STUDENT_NAME)}<br><b>المشرف:</b> {html.escape(SUPERVISOR)}<br><span>{html.escape(UNIVERSITY)}</span></div>', unsafe_allow_html=True)


def tool():
    r1, r2, r3 = st.columns([1, 3, 1])
    r1.button("الرئيسية", on_click=go, args=("home",), use_container_width=True)
    st.markdown(f'<div class="tmast">{logo_img(130)}<div class="name">{PROJECT_NAME}</div>'
                '<div class="tag">تأكد من الرابط أو الرسالة قبل ما تتفاعل معها</div></div>', unsafe_allow_html=True)
    st.markdown('<p class="ask">الصق الرابط أو الرسالة اللي وصلتك</p>', unsafe_allow_html=True)
    q = st.text_area("المحتوى", key="q", height=120, label_visibility="collapsed",
                     placeholder="مثال: http://secure-login-bank.xyz/verify")
    b1, b2, b3 = st.columns([1, 1, 1])
    b2.button("افحص", type="primary", use_container_width=True, on_click=arm)
    st.markdown('<p class="hint">أو جرّب مثالاً:</p>', unsafe_allow_html=True)
    cols = st.columns(3)
    for col, (label, val) in zip(cols, EXAMPLES.items()):
        col.button(label, key=f"ex_{label}", use_container_width=True, on_click=use_example, args=(val,))
    if st.session_state.get("run") and q.strip():
        prob, ev = analyze(model, q)
        st.markdown(report_html(prob, ev), unsafe_allow_html=True)
    st.markdown('<p class="foot">الأداة مساعدة وليست بديلاً عن الحذر؛ لا تدخل بياناتك في روابط غير موثوقة.</p>', unsafe_allow_html=True)


if st.session_state.get("page", "home") == "home":
    home()
else:
    tool()
