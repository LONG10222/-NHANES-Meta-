from __future__ import annotations

import pandas as pd
import streamlit as st

from src.knowledge.retrieval import search_knowledge


DISCLAIMER = "本系统仅用于健康宣教、课程展示和科研训练，不能替代医生诊断、治疗或用药建议。"


def render_disclaimer_box() -> None:
    st.warning(
        DISCLAIMER
        + " 如出现足部破溃、感染、发热、疼痛加重、颜色发黑、麻木加重等情况，应及时就医。中药外治、针灸、艾灸等操作应在专业人员指导下进行。"
    )


def render_home() -> None:
    st.title("糖尿病足风险提示及中医药辅助管理智能体")
    st.write("面向课程展示、科研训练和健康宣教场景的 Streamlit 原型。")
    st.markdown(
        """
        - NHANES：用于糖尿病人群风险因素分析和 proxy risk label 建模。
        - 公开指南：用于足部护理宣教知识库。
        - 公开发表临床研究：用于后续中医药外治法系统评价和 Meta 分析数据提取。
        """
    )
    render_disclaimer_box()


def render_knowledge_page(kb: pd.DataFrame) -> None:
    st.header("足部护理宣教")
    query = st.text_input("关键词检索", value="足部 检查")
    results = search_knowledge(kb, query, top_k=8)
    if results.empty:
        st.info("未找到匹配内容，可尝试输入：足部、鞋袜、破溃、中药、艾灸、就医。")
    for _, row in results.iterrows():
        with st.expander(f"{row['topic']}｜{row['question']}"):
            st.write(row["answer"])
            st.caption(f"来源：{row['source_name']}｜证据层级：{row['evidence_level']}")
            st.warning(row["caution"])


def render_evidence_page(meta_df: pd.DataFrame) -> None:
    st.header("中医药证据展示")
    st.info("本页展示的是系统评价和 Meta 分析准备流程，不声称中医药外治法已经被本项目证明有效。")
    st.subheader("Meta 分析数据提取模板")
    st.dataframe(meta_df, use_container_width=True)
    st.subheader("PRISMA 流程说明")
    st.markdown(
        """
        1. 数据库检索并去重；
        2. 标题/摘要初筛；
        3. 全文复筛；
        4. 数据提取；
        5. RoB 2 偏倚风险评价；
        6. 在研究足够同质时再考虑定量合并。
        """
    )
    st.warning("NHANES 不是中医药疗效数据集；中医药 Meta 分析应来自公开发表的临床研究文献。")
