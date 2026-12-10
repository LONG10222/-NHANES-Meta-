from __future__ import annotations

from datetime import datetime

from src.models.risk_model import RiskPrediction


PROXY_SCORE_LABEL = "教学代理分数"
PROXY_SCORE_NOTICE = "该分数来自代理标签模型或演示规则，不是糖尿病足发生概率，不能用于临床判断。"


SAFETY_TEXT = (
    "本报告仅用于健康宣教、课程展示和科研训练，不能替代医生诊断、治疗或用药建议。"
    "如出现足部破溃、感染、发热、疼痛加重、颜色发黑、麻木加重等情况，应及时就医。"
)


def generate_markdown_report(inputs: dict, prediction: RiskPrediction) -> str:
    factors = "\n".join(f"- {item}" for item in prediction.risk_factors) or "- 暂未识别到明显风险因素"
    return f"""# 糖尿病足风险提示个人报告

生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M")}

## 非诊断性风险提示

- 风险等级：{prediction.level}
- {PROXY_SCORE_LABEL}：{prediction.probability:.2f}

{PROXY_SCORE_NOTICE}

## 主要风险因素

{factors}

## 护理建议

{prediction.recommendation}

建议保持每日足部检查，注意鞋袜合脚与足部清洁干燥；任何创面处理、中药外治、针灸或艾灸均应在专业人员指导下进行。

## 关键输入

- 年龄：{inputs.get("age", "")}
- 性别：{inputs.get("sex_label", "")}
- 糖尿病病程：{inputs.get("diabetes_duration_years", "")} 年
- HbA1c：{inputs.get("hba1c", "")}%
- BMI：{inputs.get("bmi", "")}
- 吸烟史：{inputs.get("smoker_label", "")}
- 足部异常：{inputs.get("foot_abnormality_label", "")}

## 免责声明

{SAFETY_TEXT}
"""
