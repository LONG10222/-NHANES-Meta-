from __future__ import annotations

from pathlib import Path

import pandas as pd


KNOWLEDGE_COLUMNS = [
    "knowledge_id",
    "topic",
    "question",
    "answer",
    "source_type",
    "source_name",
    "evidence_level",
    "caution",
    "keywords",
]


def default_knowledge_rows() -> list[dict[str, str]]:
    caution_core = "本系统仅用于健康宣教和课程展示，不能替代医生诊断、治疗或用药建议。"
    urgent = "若出现足部破溃、感染、发热、疼痛加重、颜色发黑、麻木加重等情况，应及时就医。"
    return [
        {
            "knowledge_id": "GK001",
            "topic": "糖尿病足基本概念",
            "question": "什么是糖尿病足？",
            "answer": "糖尿病足通常与长期高血糖相关的神经病变、血管病变和感染风险有关，可表现为足部感觉减退、伤口不易愈合、溃疡或坏疽等。",
            "source_type": "guideline",
            "source_name": "IWGDF 2023; CDC",
            "evidence_level": "指南/权威健康教育资料",
            "caution": caution_core,
            "keywords": "糖尿病足;足溃疡;神经病变;血管病变",
        },
        {
            "knowledge_id": "GK002",
            "topic": "高风险因素",
            "question": "哪些因素提示糖尿病足风险较高？",
            "answer": "年龄较高、糖尿病病程长、HbA1c 控制不佳、既往足溃疡或截肢史、周围神经病变、外周动脉疾病、吸烟、肾功能受损和鞋袜不合适等都需要关注。",
            "source_type": "guideline",
            "source_name": "IWGDF 2023; ADA Standards of Care",
            "evidence_level": "指南共识",
            "caution": caution_core,
            "keywords": "高风险;病程;HbA1c;吸烟;肾功能;高血压",
        },
        {
            "knowledge_id": "GK003",
            "topic": "足部日常检查",
            "question": "糖尿病患者如何做足部自查？",
            "answer": "建议每天观察足底、脚趾缝、足跟和趾甲周围是否有水疱、破皮、红肿、渗液、颜色改变或温度异常。视力不佳者可请家属协助。",
            "source_type": "health education",
            "source_name": "CDC Diabetes Foot Care",
            "evidence_level": "权威健康教育资料",
            "caution": urgent,
            "keywords": "每日检查;足底;脚趾;红肿;破皮",
        },
        {
            "knowledge_id": "GK004",
            "topic": "鞋袜选择",
            "question": "糖尿病患者选择鞋袜要注意什么？",
            "answer": "鞋袜应合脚、柔软、透气，避免赤脚行走；穿鞋前检查鞋内是否有异物或粗糙边缘。新鞋应逐渐适应，避免长时间一次性穿着。",
            "source_type": "health education",
            "source_name": "CDC; ADA Standards of Care",
            "evidence_level": "指南/健康教育资料",
            "caution": caution_core,
            "keywords": "鞋袜;赤脚;异物;足保护",
        },
        {
            "knowledge_id": "GK005",
            "topic": "创面异常警示",
            "question": "哪些足部异常需要警惕？",
            "answer": "破溃、渗液、异味、红肿热痛、皮肤颜色变黑、疼痛突然加重、麻木加重、发热或伤口扩大，都提示需要尽快接受专业评估。",
            "source_type": "guideline",
            "source_name": "IWGDF 2023; CDC",
            "evidence_level": "指南/权威健康教育资料",
            "caution": urgent,
            "keywords": "破溃;感染;发热;颜色发黑;麻木",
        },
        {
            "knowledge_id": "GK006",
            "topic": "何时就医",
            "question": "什么时候应该就医？",
            "answer": "一旦出现足部破溃、感染表现、伤口不愈合、颜色发黑、发热、疼痛或麻木加重，应及时就医。已有糖尿病足病史者更应规律随访。",
            "source_type": "health education",
            "source_name": "CDC; ADA Standards of Care",
            "evidence_level": "权威健康教育资料",
            "caution": urgent,
            "keywords": "就医;感染;伤口;随访",
        },
        {
            "knowledge_id": "GK007",
            "topic": "中医护理宣教",
            "question": "中医护理宣教可以关注哪些方面？",
            "answer": "中医护理宣教可围绕足部保暖但避免烫伤、规律作息、饮食管理、情志调适和遵医嘱外治护理展开，定位应是辅助健康教育而非替代规范治疗。",
            "source_type": "education",
            "source_name": "TCM nursing education summary",
            "evidence_level": "宣教材料/需结合临床证据",
            "caution": "中医护理内容应与规范糖尿病足管理并行，不应延误清创、抗感染、减压、血运评估等专业处理。",
            "keywords": "中医护理;宣教;保暖;饮食;情志",
        },
        {
            "knowledge_id": "GK008",
            "topic": "中药外治法注意事项",
            "question": "中药外敷、熏洗、足浴安全吗？",
            "answer": "中药外治法在文献中常作为辅助干预被研究，但不同研究质量和方案差异较大。糖尿病足患者有感觉减退和感染风险，任何创面处理都不应自行随意尝试。",
            "source_type": "evidence caution",
            "source_name": "PRISMA/Cochrane-oriented evidence preparation",
            "evidence_level": "需系统评价进一步判断",
            "caution": "中药外治应在专业人员指导下进行；开放创面、感染或缺血风险者尤其不能自行泡洗或外敷。",
            "keywords": "中药外敷;熏洗;足浴;创面;安全",
        },
        {
            "knowledge_id": "GK009",
            "topic": "针灸/艾灸注意事项",
            "question": "针灸或艾灸能自行用于糖尿病足吗？",
            "answer": "不建议糖尿病足患者自行针灸或艾灸。感觉减退者可能无法及时感知烫伤或损伤，感染和创面恶化风险需要专业评估。",
            "source_type": "safety caution",
            "source_name": "Clinical safety education",
            "evidence_level": "安全边界声明",
            "caution": "针灸、艾灸等操作应在专业人员指导下进行，且不能替代医生诊疗。",
            "keywords": "针灸;艾灸;烫伤;专业指导",
        },
        {
            "knowledge_id": "GK010",
            "topic": "项目边界与免责声明",
            "question": "这个系统能诊断糖尿病足吗？",
            "answer": "不能。本项目是课程展示、科研训练和健康宣教辅助原型，只做非诊断性风险提示和资料检索展示。",
            "source_type": "project disclaimer",
            "source_name": "Project safety statement",
            "evidence_level": "项目边界",
            "caution": caution_core + " " + urgent,
            "keywords": "免责声明;非诊断;课程展示;健康宣教",
        },
    ]


def build_default_knowledge_base(path: str | Path) -> pd.DataFrame:
    df = pd.DataFrame(default_knowledge_rows(), columns=KNOWLEDGE_COLUMNS)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return df


def load_knowledge_base(path: str | Path) -> pd.DataFrame:
    try:
        df = pd.read_csv(path)
    except FileNotFoundError:
        return build_default_knowledge_base(path)
    for col in KNOWLEDGE_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    return df[KNOWLEDGE_COLUMNS]
