import streamlit as st
import random
import smtplib
from database import save_data

# ---------------- PAGE ----------------
st.set_page_config(page_title="Yoga Login 🧘‍♀️", layout="centered")

# ---------------- STYLE ----------------
st.markdown("""
<style>

/* Background */
[data-testid="stAppViewContainer"] {
    background-image: url("https://images.unsplash.com/photo-1552196563-55cd4e45efb3");
    background-size: cover;
    background-position: center;
}

/* Dark overlay */
[data-testid="stAppViewContainer"]::before {
    content: "";
    position: fixed;
    width: 100%;
    height: 100%;
    background: rgba(0,0,0,0.5);
}

/* Title */
h1 {
    font-size: 75px !important;
    color: white !important;
    text-align: center;
}

/* Section headers */
h2 {
    font-size: 40px !important;
    color: #ffffff !important;
}

/* Labels */
label {
    font-size: 40px !important;
    color: white !important;
}

/* Input fields */
input {
    font-size: 40px !important;
    border-radius: 12px !important;
    padding: 12px !important;
}

/* Buttons */
button {
    font-size: 40px !important;
    padding: 14px 30px !important;
    border-radius: 12px !important;
    background-color: #4CAF50 !important;
    color: white !important;
}

</style>
""", unsafe_allow_html=True)

# ---------------- TITLE ----------------
st.markdown("<h1>🧘 Yoga Login</h1>", unsafe_allow_html=True)

# ---------------- SECTION 1 ----------------
st.markdown("## 👤 Personal Details")

name = st.text_input("👤 Enter Name")
email = st.text_input("📧 Enter Email")
age = st.number_input("🎂 Enter Age", min_value=1, max_value=100)

# ---------------- OTP STORAGE ----------------
if "otp" not in st.session_state:
    st.session_state.otp = None

# ---------------- SEND OTP ----------------
def send_otp(email):
    if not email or "@" not in email:
        st.warning("⚠️ Please enter valid email")
        return

    otp = random.randint(1000, 9999)
    st.session_state.otp = str(otp)

    sender_email = "your_email@gmail.com"
    sender_password = "your_app_password"

    message = f"Subject: OTP Verification\n\nYour OTP is {otp}"

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, email, message)
        server.quit()

        st.success("📩 OTP sent successfully!")

    except Exception as e:
        st.error(f"Error ❌ {e}")

# ---------------- SECTION 2 ----------------
st.markdown("## 📩 OTP Verification")

if st.button("📨 Send OTP"):
    send_otp(email)

user_otp = st.text_input("🔐 Enter OTP")

# ---------------- SECTION 3 ----------------
st.markdown("## ✅ Verify & Save")

if st.button("🚀 Verify & Save"):
    if not name or not email:
        st.warning("⚠️ Fill all details")
    elif user_otp == st.session_state.otp:
        save_data(name, email, age)
        st.success("🎉 Data Saved Successfully!")
    else:
        st.error("❌ Invalid OTP")