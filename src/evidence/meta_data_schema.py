from __future__ import annotations

import pandas as pd


META_LITERATURE_COLUMNS = [
    "study_id",
    "first_author",
    "year",
    "country",
    "study_design",
    "sample_size_total",
    "sample_size_intervention",
    "sample_size_control",
    "diagnostic_criteria",
    "wagner_grade",
    "intervention_type",
    "intervention_detail",
    "control_detail",
    "treatment_duration",
    "outcome_total_effective_rate",
    "outcome_wound_healing_rate",
    "outcome_wound_area_before",
    "outcome_wound_area_after",
    "outcome_healing_time",
    "adverse_events",
    "notes",
]


ROB2_COLUMNS = [
    "study_id",
    "randomization_process",
    "deviations_from_intended_interventions",
    "missing_outcome_data",
    "measurement_of_outcome",
    "selection_of_reported_result",
    "overall_bias",
    "reviewer_notes",
]


PRISMA_COLUMNS = [
    "stage",
    "records_count",
    "exclusion_reason",
    "notes",
]


def empty_meta_template() -> pd.DataFrame:
    return pd.DataFrame(columns=META_LITERATURE_COLUMNS)


def rob2_template() -> pd.DataFrame:
    return pd.DataFrame(columns=ROB2_COLUMNS)


def prisma_template() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"stage": "Identification - database records", "records_count": "", "exclusion_reason": "", "notes": ""},
            {"stage": "Screening - title/abstract", "records_count": "", "exclusion_reason": "", "notes": ""},
            {"stage": "Eligibility - full text", "records_count": "", "exclusion_reason": "", "notes": ""},
            {"stage": "Included - qualitative synthesis", "records_count": "", "exclusion_reason": "", "notes": ""},
            {"stage": "Included - meta-analysis", "records_count": "", "exclusion_reason": "", "notes": ""},
        ],
        columns=PRISMA_COLUMNS,
    )
