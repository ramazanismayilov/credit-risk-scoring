import streamlit as st
import pandas as pd
import joblib

model = joblib.load("bnpl_model.pkl")

def classify_user(risk_score):
    if risk_score < 0.25:
        return "Approve"
    elif risk_score < 0.45:
        return "Approve (Low Limit)"
    elif risk_score < 0.65:
        return "Manual Review"
    else:
        return "Reject"

def calculate_limit(risk_score, income):
    base_limit = min(income * 0.3, 500)
    return round(max(0, base_limit * (1 - risk_score)), 2)

st.set_page_config(page_title="BNPL Risk Engine", page_icon="💳")
st.title("💳 BNPL Risk Scoring System")

st.subheader("👤 Personal Information")
first_name = st.text_input("First Name")
last_name = st.text_input("Last Name")

age = st.number_input("Age", 18, 75, 25)
gender = st.selectbox("Gender", ["male", "female", "other"])
education_level = st.selectbox("Education Level", ["Bachelor", "Master", "PhD"])

st.subheader("💰 Financial Information")
monthly_income = st.number_input("Monthly Income (£)", 0, 10000, 1200)
monthly_rent = st.number_input("Monthly Rent (£)", 0, 4000, 800)
scholarship_amount = st.number_input("Scholarship Amount (£)", 0, 3000, 0)

food_expenses = st.number_input("Food Expenses (£)", 0, 500, 150)
utilities_expenses = st.number_input("Utilities Expenses (£)", 0, 300, 100)
entertainment_expenses = st.number_input("Entertainment Expenses (£)", 0, 300, 80)

monthly_transactions_amount = st.number_input(
    "Monthly Transactions Amount (£)", 0, 5000, 900
)
num_transactions = st.number_input(
    "Number of Monthly Transactions", 1, 200, 25
)

st.subheader("📚 Student & Work Info")
student_gpa = st.number_input("Student GPA", 2.0, 4.0, 3.0, step=0.01)
student_certifications_count = st.number_input(
    "Certifications Count", 0, 10, 1
)

is_freelancer = st.selectbox("Freelancer?", ["no", "yes"])

st.subheader("🏦 Credit History")
credit_history_num_loans = st.number_input(
    "Number of Previous Loans", 0, 10, 1
)
credit_history_num_defaults = st.number_input(
    "Number of Defaults", 0, 5, 0
)
credit_history_max_delay_days = st.number_input(
    "Max Payment Delay (days)", 0, 120, 5
)

input_data = pd.DataFrame([{
    "age": age,
    "gender": gender,
    "education_level": education_level,
    "monthly_income": monthly_income,
    "monthly_rent": monthly_rent,
    "food_expenses": food_expenses,
    "utilities_expenses": utilities_expenses,
    "entertainment_expenses": entertainment_expenses,
    "monthly_transactions_amount": monthly_transactions_amount,
    "num_transactions": num_transactions,
    "credit_history_num_loans": credit_history_num_loans,
    "credit_history_num_defaults": credit_history_num_defaults,
    "credit_history_max_delay_days": credit_history_max_delay_days,
    "scholarship_amount": scholarship_amount,
    "student_gpa": student_gpa,
    "student_certifications_count": student_certifications_count,
    "is_freelancer": 1 if is_freelancer == "yes" else 0
}])

if st.button("🚀 Calculate Risk Score"):
    proba = model.predict_proba(input_data)[0]

    risk_score = (
        proba[0] * 0.0 +   
        proba[1] * 0.5 +  
        proba[2] * 1.0     
    )

    decision = classify_user(risk_score)
    limit = calculate_limit(risk_score, monthly_income)

    st.subheader("📊 Result")
    st.metric("Risk Score", f"{risk_score:.2f}")
    st.metric("Decision", decision)
    st.metric("BNPL Limit (£)", limit)

    st.progress(int(risk_score * 100))
