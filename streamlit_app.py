import streamlit as st
import pandas as pd
import cv2
import numpy as np
import google.generativeai as genai
from datetime import datetime

# ==========================================
# 1. إعدادات الصفحة والهوية البصرية
# ==========================================
st.set_page_config(
    page_title="سنتر الأستاذ/ محمد السعيد",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700&display=swap');
html, body, [class*="css"] { font-family: 'Tajawal', sans-serif; direction: rtl; text-align: right; }
.stApp { background-color: #F0F8FF; }
h1, h2, h3 { color: #0277BD !important; }
.stButton>button { width: 100%; height: 60px; border-radius: 15px; background: linear-gradient(45deg, #0277BD, #01579B); color: white; border: none; font-size: 18px; margin-bottom: 10px; font-weight:bold; }
div[data-testid="stCameraInput"] button { background-color: #FF9800; color: white; border-radius: 50%; height: 70px; width: 70px; border: 3px solid white; }
.content-card { background: white; padding: 15px; border-radius: 12px; border-right: 5px solid #0277BD; margin-bottom: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
.trick-box { background: #FFF3E0; color: #E65100; padding: 15px; border-radius: 10px; border: 2px dashed #FF9800; margin-top: 10px; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. الذاكرة والإعدادات
# ==========================================
if 'attendance' not in st.session_state: st.session_state.attendance = []
if 'scores' not in st.session_state: st.session_state.scores = []

with st.sidebar:
    st.header("⚙️ الإعدادات")
    api_key = st.text_input("مفتاح Google API", type="password")
    if api_key:
        genai.configure(api_key=api_key)
        st.success("النظام متصل بالسحابة 🟢")

st.markdown("<h1 style='text-align: center;'>🏛️ سنتر الأستاذ/ محمد السعيد</h1>", unsafe_allow_html=True)
st.caption("نظام إدارة تعليمي ذكي | معلم خبير (لغة عربية وتربية إسلامية)")

# ==========================================
# 3. التطبيق
# ==========================================
tab1, tab2, tab3, tab4 = st.tabs(["📸 الحضور", "🧠 الستتر", "📝 التصحيح", "💾 البيانات"])

# --- الحضور ---
with tab1:
    st.header("تسجيل الحضور (QR)")
    cam = st.camera_input("Scanner", label_visibility="collapsed")
    if cam:
        bytes_data = cam.getvalue()
        img = cv2.imdecode(np.frombuffer(bytes_data, np.uint8), cv2.IMREAD_COLOR)
        detector = cv2.QRCodeDetector()
        data, _, _ = detector.detectAndDecode(img)
        if data:
            now = datetime.now().strftime("%I:%M %p")
            today = datetime.now().strftime("%Y-%m-%d")
            # منع التكرار
            if not any(d['id'] == data and d['date'] == today for d in st.session_state.attendance):
                st.session_state.attendance.append({'id': data, 'time': now, 'date': today, 'status': '✅'})
                st.success(f"تم تسجيل الطالب: {data}")
                st.balloons()
            else:
                st.warning(f"⚠️ الطالب {data} مسجل حضور بالفعل اليوم!")

# --- الستتر (التحضير) ---
with tab2:
    st.header("المعلم المساعد (الستتر)")
    c1, c2, c3 = st.columns(3)
    subj = c1.selectbox("المادة", ["لغة عربية", "تربية إسلامية"])
    grade = c2.selectbox("الصف", ["الرابع", "الخامس", "السادس", "ع1", "ع2", "ع3"])
    topic = c3.text_input("عنوان الدرس")
    
    if st.button("🚀 ابدأ التحضير") and api_key and topic:
        model = genai.GenerativeModel('gemini-1.5-flash')
        prompt = f"""
        أنت الأستاذ محمد السعيد (خبرة 30 سنة). اشرح درس '{topic}' في مادة '{subj}' للصف '{grade}'.
        الهيكل المطلوب:
        1. قصة قصيرة جداً ومشوقة كمدخل (Hook).
        2. استنتاج القاعدة من القصة.
        3. الشرح المبسط + الشواهد (قرآن/شعر).
        4. فقرة مميزة بعنوان 'خلي بالك وقع هنا اللي كانوا هنا' (للتريكات).
        5. تدريب سريع.
        نسق الإجابة بشكل جميل.
        """
        with st.spinner("جارٍ استحضار الخبرة التربوية..."):
            res = model.generate_content(prompt).text
            # تنسيق صندوق التريكات
            final_res = res.replace("خلي بالك", "<div class='trick-box'>🔥 خلي بالك").replace("اللي كانوا هنا", "اللي كانوا هنا</div>")
            st.markdown(f"<div class='content-card'>{final_res}</div>", unsafe_allow_html=True)

# --- التصحيح ---
with tab3:
    st.header("المصحح الآلي")
    s_name = st.text_input("اسم الطالب")
    exam_cam = st.camera_input("Exam Camera", label_visibility="collapsed")
    
    if st.button("🔍 صحح الورقة") and exam_cam and s_name and api_key:
        model = genai.GenerativeModel('gemini-1.5-flash')
        with st.spinner("جارٍ قراءة الخط والتصحيح..."):
            prompt = "أنت مصحح أمين. صحح الورقة، قدر الدرجة من 20، حدد نقاط الضعف، واكتب نصيحة لولي الأمر."
            res = model.generate_content([prompt, {"mime_type": "image/jpeg", "data": exam_cam.getvalue()}]).text
            
            st.markdown(f"<div class='content-card'>{res}</div>", unsafe_allow_html=True)
            st.session_state.scores.append({'name': s_name, 'result': res[:100]+"...", 'date': str(datetime.now().date())})
            
            # زر الواتساب
            msg = f"تقرير الطالب {s_name}: {res}"
            link = f"https://wa.me/?text={msg.replace(' ', '%20').replace(chr(10), '%0A')}"
            st.markdown(f"<a href='{link}' target='_blank'><button style='background:#25D366; color:white; width:100%; border:none; padding:10px; border-radius:10px;'>📲 إرسال واتساب</button></a>", unsafe_allow_html=True)

# --- البيانات ---
with tab4:
    st.header("📦 الأرشيف اليومي")
    st.warning("⚠️ لا تنس تحميل الملفات قبل إغلاق الصفحة!")
    
    if st.session_state.attendance:
        df = pd.DataFrame(st.session_state.attendance)
        st.dataframe(df)
        st.download_button("📥 تحميل الحضور (Excel)", df.to_csv(index=False).encode('utf-8-sig'), "attendance.csv")
    
    if st.session_state.scores:
        df2 = pd.DataFrame(st.session_state.scores)
        st.dataframe(df2)
        st.download_button("📥 تحميل الدرجات (Excel)", df2.to_csv(index=False).encode('utf-8-sig'), "scores.csv")
