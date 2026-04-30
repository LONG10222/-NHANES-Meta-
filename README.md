# 基于无门槛公共数据与循证证据的糖尿病足风险提示及中医药辅助管理智能体

本项目是一个课程/科研展示型原型，面向糖尿病足风险提示、足部护理宣教和中医药外治法证据整理场景。系统不用于临床诊断，不能替代医生诊断、治疗或用药建议。

## 项目结构

```text
diabetic-foot-tcm-agent/
├── app.py
├── config/
├── data/
│   ├── raw/nhanes/
│   ├── processed/
│   └── evidence/
├── scripts/
├── src/
├── notebooks/
├── outputs/
└── tests/
```

## 数据和证据来源

- NHANES CDC/NCHS 官方公开数据：用于糖尿病人群风险因素分析和 proxy label 建模。
- IWGDF 2023、CDC Diabetes Foot Care、ADA Standards of Care：用于护理宣教知识库。
- PRISMA 2020、Cochrane Handbook、RoB 2：用于系统评价和 Meta 分析准备流程。
- 公开发表临床研究文献：用于后续中医药外治法 Meta 分析数据提取。

重要边界：NHANES 不是中医药疗效数据集；中医药 Meta 分析数据应来自公开发表的临床研究文献。

## 安装方法

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows:

```bat
.venv\Scripts\activate
pip install -r requirements.txt
```

## 运行方法

推荐先跑完整流程：

```bash
python scripts/run_all.py
streamlit run app.py
```

也可以分步运行：

```bash
python scripts/download_nhanes.py
python scripts/prepare_nhanes.py
python scripts/build_risk_dataset.py
python scripts/train_risk_model.py
python scripts/build_knowledge_base.py
streamlit run app.py
```

如果 NHANES 下载失败或暂无 XPT 文件，项目会生成清晰标注的 synthetic demo fallback，以保证课堂展示和网页功能可以本地跑通。真实分析时请先成功下载并转换 NHANES 数据。

## NHANES 数据处理步骤

1. `download_nhanes.py` 根据 `config/data_sources.yaml` 下载公开 XPT 文件。
2. `prepare_nhanes.py` 将 XPT 转换为 CSV。
3. `build_risk_dataset.py` 以 `SEQN` 合并人口学、问卷、体检和实验室模块。
4. 根据自报糖尿病、HbA1c、空腹血糖、胰岛素或降糖药使用筛选糖尿病人群。
5. 构建糖尿病足高风险 proxy label，并输出：
   - `data/processed/nhanes_risk_dataset.csv`
   - `data/processed/nhanes_data_dictionary.csv`
   - `outputs/reports/missing_variables_report.md`

## 风险模型训练

```bash
python scripts/train_risk_model.py
```

输出：

- `outputs/models/nhanes_risk_model.pkl`
- `outputs/reports/model_metrics.json`
- `outputs/reports/model_card.md`
- `outputs/figures/feature_importance.png`

模型目标是非诊断性风险提示，标签是基于风险因素累积构建的 proxy label，不是糖尿病足临床确诊标签。

## Meta 分析准备流程

```bash
python scripts/build_knowledge_base.py
```

生成：

- `data/evidence/meta_literature_template.csv`
- `data/evidence/tcm_intervention_terms.csv`
- `data/evidence/outcome_terms.csv`
- `data/evidence/prisma_screening_template.csv`
- `data/evidence/rob2_assessment_template.csv`
- `outputs/reports/search_strategy.md`

## Streamlit 使用说明

```bash
streamlit run app.py
```

页面包括：

- 首页：项目介绍、数据来源、免责声明。
- 风险自查：输入年龄、病程、HbA1c、BMI、吸烟、高血压、足部异常等信息。
- 足部护理宣教：基于知识库进行关键词检索。
- 中医药证据展示：展示中医药外治法证据整理和 Meta 分析模板。
- 个人提示报告：生成并导出 Markdown/TXT 报告。

## 第一版运行验证

当前第一版已在本地完成基础验证：

- Python 测试：`5 passed`
- 语法编译检查：通过
- Streamlit 本地页面：`http://127.0.0.1:8501` 返回 `HTTP 200`
- NHANES 风险数据集：已基于公开 XPT 文件生成 `1837` 条成人糖尿病相关样本
- 模型文件：已生成 `outputs/models/nhanes_risk_model.pkl`
- 当前演示模型指标：AUC `0.9877`，Accuracy `0.9457`，Recall `0.9462`，Precision `0.9420`，F1 `0.9441`，Brier Score `0.0819`

请注意：上述指标来自本项目构建的 proxy label，适合课程展示和科研训练，不代表临床诊断效能。

## GitHub 第一版上传

目标仓库：

```text
https://github.com/LONG10222/-NHANES-Meta-
```

本项目已配置 `.gitignore`：

- 不上传 `.venv/` 虚拟环境；
- 不上传 `data/raw/nhanes/**/*.XPT` 原始大文件；
- 保留处理后示例数据、模型、报告、知识库和循证模板，便于课程展示复现。

上传命令：

```bash
git add .
git commit -m "Initial diabetic foot TCM agent project"
git push -u origin main
```

## 免责声明

本系统仅用于健康宣教、课程展示和科研训练，不能替代医生诊断、治疗或用药建议。如果出现足部破溃、感染、发热、疼痛加重、颜色发黑、麻木加重等情况，应及时就医。中药外治、针灸、艾灸等操作应在专业人员指导下进行。对糖尿病足患者，任何创面处理都不应自行随意尝试。

## 后续扩展方向

- 增加更多 NHANES 周期和变量自动映射。
- 引入复杂抽样权重分析。
- 对接人工标注的文献筛选和数据提取结果。
- 添加 PRISMA 流程图和森林图生成。
- 加入更严格的模型校准、外部验证和公平性评估。
