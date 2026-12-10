from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from src.evidence.evidence_extractor import load_meta_template
from src.knowledge.knowledge_base import load_knowledge_base
from src.models.risk_model import predict_risk_from_inputs
from src.ui.pages import render_disclaimer_box, render_evidence_page, render_home, render_knowledge_page
from src.ui.report_generator import PROXY_SCORE_LABEL, PROXY_SCORE_NOTICE, generate_markdown_report


PROJECT_ROOT = Path(__file__).resolve().parent
MODEL_PATH = PROJECT_ROOT / "outputs/models/nhanes_risk_model.pkl"
KB_PATH = PROJECT_ROOT / "data/evidence/guideline_knowledge.csv"
META_TEMPLATE_PATH = PROJECT_ROOT / "data/evidence/meta_literature_template.csv"


@st.cache_resource
def load_model():
    try:
        if MODEL_PATH.exists():
            return joblib.load(MODEL_PATH)
    except Exception as exc:
        st.sidebar.warning(f"模型加载失败，已使用规则模型: {exc}")
    return None


@st.cache_data
def load_kb() -> pd.DataFrame:
    return load_knowledge_base(KB_PATH)


@st.cache_data
def load_meta() -> pd.DataFrame:
    return load_meta_template(META_TEMPLATE_PATH)


def collect_risk_inputs() -> dict:
    st.header("风险自查")
    render_disclaimer_box()
    col1, col2 = st.columns(2)
    with col1:
        age = st.number_input("年龄", min_value=18, max_value=100, value=60)
        sex_label = st.selectbox("性别", ["男", "女"])
        duration = st.number_input("糖尿病病程（年）", min_value=0.0, max_value=60.0, value=8.0, step=0.5)
        hba1c = st.number_input("HbA1c（%）", min_value=4.0, max_value=16.0, value=7.5, step=0.1)
        bmi = st.number_input("BMI", min_value=14.0, max_value=60.0, value=27.0, step=0.1)
    with col2:
        glucose = st.number_input("空腹血糖（mg/dL，可选估计）", min_value=60.0, max_value=400.0, value=130.0, step=1.0)
        systolic_bp = st.number_input("收缩压（mmHg）", min_value=80.0, max_value=240.0, value=132.0, step=1.0)
        egfr = st.number_input("eGFR（可选估计）", min_value=5.0, max_value=150.0, value=85.0, step=1.0)
        smoker_label = st.selectbox("是否有吸烟史", ["否", "是"])
        foot_abnormality_label = st.selectbox("是否有足部异常（破皮、红肿、麻木加重等）", ["否", "是"])

    return {
        "age": age,
        "sex": 1 if sex_label == "男" else 2,
        "sex_label": sex_label,
        "diabetes_duration_years": duration,
        "hba1c": hba1c,
        "fasting_glucose": glucose,
        "bmi": bmi,
        "systolic_bp": systolic_bp,
        "smoker": 1 if smoker_label == "是" else 0,
        "smoker_label": smoker_label,
        "egfr": egfr,
        "total_cholesterol": 190,
        "hdl_cholesterol": 48,
        "foot_abnormality": 1 if foot_abnormality_label == "是" else 0,
        "foot_abnormality_label": foot_abnormality_label,
    }


def render_risk_page() -> None:
    model = load_model()
    inputs = collect_risk_inputs()
    if st.button("生成风险提示", type="primary"):
        prediction = predict_risk_from_inputs(inputs, model)
        st.subheader(prediction.level)
        st.metric(PROXY_SCORE_LABEL, f"{prediction.probability:.2f}")
        st.caption(PROXY_SCORE_NOTICE)
        if prediction.risk_factors:
            st.write("主要提示因素：")
            for item in prediction.risk_factors:
                st.write(f"- {item}")
        st.info(prediction.recommendation)
        st.session_state["last_inputs"] = inputs
        st.session_state["last_prediction"] = prediction


def render_report_page() -> None:
    st.header("个人提示报告")
    inputs = st.session_state.get("last_inputs")
    prediction = st.session_state.get("last_prediction")
    if not inputs or not prediction:
        st.info("请先在“风险自查”页面生成一次风险提示。")
        return
    report = generate_markdown_report(inputs, prediction)
    st.markdown(report)
    st.download_button("导出 Markdown 报告", data=report, file_name="diabetic_foot_risk_report.md", mime="text/markdown")
    st.download_button("导出 TXT 报告", data=report, file_name="diabetic_foot_risk_report.txt", mime="text/plain")


def main() -> None:
    st.set_page_config(page_title="糖尿病足风险提示与中医药辅助管理智能体", layout="wide")
    st.sidebar.title("导航")
    page = st.sidebar.radio("页面", ["首页", "风险自查", "足部护理宣教", "中医药证据展示", "个人提示报告"])
    st.sidebar.caption("课程展示 / 科研训练 / 健康宣教原型")
    if page == "首页":
        render_home()
    elif page == "风险自查":
        render_risk_page()
    elif page == "足部护理宣教":
        render_knowledge_page(load_kb())
    elif page == "中医药证据展示":
        render_evidence_page(load_meta())
    elif page == "个人提示报告":
        render_report_page()


if __name__ == "__main__":
    main()
