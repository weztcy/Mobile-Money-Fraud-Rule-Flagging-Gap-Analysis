"""
Generates the native Power BI Project (.pbip) with Star Schema SemanticModel (model.bim)
and single-page Dark-Mode Report in native PBIR format for Power BI Desktop.
"""

import json
import shutil
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATASET_DIR = ROOT / "dataset"
PBI_DIR = Path(__file__).resolve().parent
PROJECT_NAME = "Mobile_Money_Fraud_Rule_Flagging_Gap_Analysis"
PAGE_ID = "ReportSectionFraudGap01"

SM_DIR = PBI_DIR / f"{PROJECT_NAME}.SemanticModel"
RPT_DIR = PBI_DIR / f"{PROJECT_NAME}.Report"
DEF_DIR = RPT_DIR / "definition"
PAGES_DIR = DEF_DIR / "pages"
PAGE_DIR = PAGES_DIR / PAGE_ID
VISUALS_DIR = PAGE_DIR / "visuals"
RES_DIR = RPT_DIR / "StaticResources" / "RegisteredResources"


def make_m_csv(filename: str, types: list[tuple[str, str]]) -> list[str]:
    path_str = str(DATASET_DIR / filename).replace('"', '""')
    type_pairs = ", ".join(f'{{"{col}", {mtype}}}' for col, mtype in types)
    return [
        "let",
        f'    Source = Csv.Document(File.Contents("{path_str}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        "    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
        f'    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {{{type_pairs}}}, "en-US")',
        "in",
        "    ChangedTypes",
    ]


def build_model_bim() -> dict:
    fact_hourly_cols = [
        ("step", "int64", "Int64.Type"),
        ("type", "string", "type text"),
        ("amount_tier", "string", "type text"),
        ("isFraud", "int64", "Int64.Type"),
        ("isFlaggedFraud", "int64", "Int64.Type"),
        ("tx_count", "int64", "Int64.Type"),
        ("total_amount", "double", "type number"),
        ("fraud_count", "int64", "Int64.Type"),
        ("fraud_amount", "double", "type number"),
        ("flagged_count", "int64", "Int64.Type"),
        ("flagged_amount", "double", "type number"),
        ("missed_fraud_count", "int64", "Int64.Type"),
        ("missed_fraud_amount", "double", "type number"),
        ("account_drain_count", "int64", "Int64.Type"),
        ("fraud_drain_count", "int64", "Int64.Type"),
        ("orig_zero_bal_count", "int64", "Int64.Type"),
        ("dest_zero_bal_count", "int64", "Int64.Type"),
    ]

    fact_fraud_cols = [
        ("step", "int64", "Int64.Type"),
        ("day", "int64", "Int64.Type"),
        ("hour_of_day", "int64", "Int64.Type"),
        ("time_period", "string", "type text"),
        ("type", "string", "type text"),
        ("amount", "double", "type number"),
        ("amount_tier", "string", "type text"),
        ("nameOrig", "string", "type text"),
        ("oldbalanceOrg", "double", "type number"),
        ("newbalanceOrig", "double", "type number"),
        ("nameDest", "string", "type text"),
        ("oldbalanceDest", "double", "type number"),
        ("newbalanceDest", "double", "type number"),
        ("orig_balance_error", "double", "type number"),
        ("dest_balance_error", "double", "type number"),
        ("is_account_drain", "int64", "Int64.Type"),
        ("is_dest_zero_bal_tx", "int64", "Int64.Type"),
        ("is_gt_200k", "int64", "Int64.Type"),
        ("is_10m_cap", "int64", "Int64.Type"),
        ("isFraud", "int64", "Int64.Type"),
        ("isFlaggedFraud", "int64", "Int64.Type"),
        ("detection_outcome", "string", "type text"),
    ]

    dim_step_cols = [
        ("step", "int64", "Int64.Type"),
        ("day", "int64", "Int64.Type"),
        ("day_label", "string", "type text"),
        ("hour_of_day", "int64", "Int64.Type"),
        ("hour_label", "string", "type text"),
        ("time_period", "string", "type text"),
        ("week_num", "int64", "Int64.Type"),
        ("week_label", "string", "type text"),
        ("is_off_peak", "int64", "Int64.Type"),
    ]

    dim_channel_cols = [
        ("type", "string", "type text"),
        ("channel_group", "string", "type text"),
        ("fraud_eligible", "int64", "Int64.Type"),
        ("sort_order", "int64", "Int64.Type"),
    ]

    dim_tier_cols = [
        ("amount_tier", "string", "type text"),
        ("tier_short", "string", "type text"),
        ("above_200k", "int64", "Int64.Type"),
        ("sort_order", "int64", "Int64.Type"),
    ]

    def mk_table(name, filename, col_defs, measures=None, sort_by_map=None, format_map=None):
        no_sum = {"step", "day", "hour_of_day", "week_num", "sort_order", "isFraud", "isFlaggedFraud", "fraud_eligible", "above_200k", "is_off_peak"}
        sort_by_map = sort_by_map or {}
        format_map = format_map or {}
        cols_json = []
        for c, dtype, _ in col_defs:
            col_obj = {"name": c, "dataType": dtype, "sourceColumn": c}
            if dtype in ("int64", "double") and c in no_sum:
                col_obj["summarizeBy"] = "none"
            if c in sort_by_map:
                col_obj["sortByColumn"] = sort_by_map[c]
            if c in format_map:
                col_obj["formatString"] = format_map[c]
            cols_json.append(col_obj)

        t = {
            "name": name,
            "columns": cols_json,
            "partitions": [
                {
                    "name": f"{name}_partition",
                    "mode": "import",
                    "source": {
                        "type": "m",
                        "expression": make_m_csv(filename, [(c, mtype) for c, _, mtype in col_defs]),
                    },
                }
            ],
        }
        if measures:
            t["measures"] = measures
        return t

    measures = [
        {"name": "Total Transaksi", "expression": "SUM(fact_hourly_channel[tx_count])", "formatString": "#,##0"},
        {"name": "Total Volume Transaksi", "expression": "SUM(fact_hourly_channel[total_amount])", "formatString": "#,##0"},
        {"name": "Total Kasus Fraud", "expression": "SUM(fact_hourly_channel[fraud_count])", "formatString": "#,##0"},
        {"name": "Tingkat Fraud (%)", "expression": "DIVIDE([Total Kasus Fraud], [Total Transaksi], 0)", "formatString": "0.00%"},
        {"name": "Nilai Fraud", "expression": "SUM(fact_hourly_channel[fraud_amount])", "formatString": "#,##0"},
        {"name": "Nilai Fraud (Miliar)", "expression": "DIVIDE(SUM(fact_hourly_channel[fraud_amount]), 1000000000, 0)", "formatString": "#,##0.00\" M\""},
        {"name": "Porsi Nilai Fraud (%)", "expression": "DIVIDE([Nilai Fraud], [Total Volume Transaksi], 0)", "formatString": "0.00%"},
        {"name": "Kasus Terdeteksi (Flagged)", "expression": "SUM(fact_hourly_channel[flagged_count])", "formatString": "#,##0"},
        {"name": "Recall Aturan Eksisting (%)", "expression": "DIVIDE([Kasus Terdeteksi (Flagged)], [Total Kasus Fraud], 0)", "formatString": "0.00%"},
        {"name": "Fraud Lolos Deteksi", "expression": "SUM(fact_hourly_channel[missed_fraud_count])", "formatString": "#,##0"},
        {"name": "Rasio Fraud Lolos (%)", "expression": "DIVIDE([Fraud Lolos Deteksi], [Total Kasus Fraud], 0)", "formatString": "0.00%"},
        {"name": "Nilai Fraud Lolos (Miliar)", "expression": "DIVIDE(SUM(fact_hourly_channel[missed_fraud_amount]), 1000000000, 0)", "formatString": "#,##0.00\" M\""},
        {"name": "Nilai Fraud Terdeteksi (Miliar)", "expression": "DIVIDE(SUM(fact_hourly_channel[flagged_amount]), 1000000000, 0)", "formatString": "#,##0.00\" M\""},
        {"name": "Kasus Fraud Drain Saldo", "expression": "SUM(fact_hourly_channel[fraud_drain_count])", "formatString": "#,##0"},
        {"name": "Rasio Fraud Drain Saldo (%)", "expression": "DIVIDE([Kasus Fraud Drain Saldo], [Total Kasus Fraud], 0)", "formatString": "0.00%"},
        {"name": "Total Transaksi (Juta)", "expression": "DIVIDE([Total Transaksi], 1000000, 0)", "formatString": "#,##0.00\" Jt\""},
    ]

    return {
        "name": PROJECT_NAME,
        "compatibilityLevel": 1567,
        "model": {
            "culture": "en-US",
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "tables": [
                mk_table("fact_hourly_channel", "paysim_fact_hourly_channel.csv", fact_hourly_cols, measures=measures),
                mk_table(
                    "fact_fraud_cases",
                    "paysim_fact_fraud_cases.csv",
                    fact_fraud_cols,
                    format_map={"amount": "#,##0", "oldbalanceOrg": "#,##0", "newbalanceOrig": "#,##0"},
                ),
                mk_table("dim_step", "paysim_dim_step.csv", dim_step_cols, sort_by_map={"day_label": "day", "hour_label": "hour_of_day", "week_label": "week_num"}),
                mk_table("dim_channel", "paysim_dim_channel.csv", dim_channel_cols, sort_by_map={"type": "sort_order", "channel_group": "sort_order"}),
                mk_table("dim_amount_tier", "paysim_dim_amount_tier.csv", dim_tier_cols, sort_by_map={"tier_short": "sort_order", "amount_tier": "sort_order"}),
            ],
            "relationships": [
                {"name": "rel_hourly_step", "fromTable": "fact_hourly_channel", "fromColumn": "step", "toTable": "dim_step", "toColumn": "step"},
                {"name": "rel_hourly_channel", "fromTable": "fact_hourly_channel", "fromColumn": "type", "toTable": "dim_channel", "toColumn": "type"},
                {"name": "rel_hourly_tier", "fromTable": "fact_hourly_channel", "fromColumn": "amount_tier", "toTable": "dim_amount_tier", "toColumn": "amount_tier"},
                {"name": "rel_fraud_step", "fromTable": "fact_fraud_cases", "fromColumn": "step", "toTable": "dim_step", "toColumn": "step"},
                {"name": "rel_fraud_channel", "fromTable": "fact_fraud_cases", "fromColumn": "type", "toTable": "dim_channel", "toColumn": "type"},
                {"name": "rel_fraud_tier", "fromTable": "fact_fraud_cases", "fromColumn": "amount_tier", "toTable": "dim_amount_tier", "toColumn": "amount_tier"},
            ],
        },
    }


def vid() -> str:
    return uuid.uuid4().hex[:20]


def col_field(entity, prop):
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def meas_field(entity, prop):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def solid_color(hex_color):
    return {"solid": {"color": {"expr": {"Literal": {"Value": f"'{hex_color}'"}}}}}


def lit_str(s):
    return {"expr": {"Literal": {"Value": f"'{s}'"}}}


def lit_bool(b):
    return {"expr": {"Literal": {"Value": "true" if b else "false"}}}


def lit_num(n):
    return {"expr": {"Literal": {"Value": f"{n}D"}}}


def wrap_visual(x, y, w, h, z, visual_body: dict) -> dict:
    name = vid()
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.15.0/schema.json",
        "name": name,
        "position": {"x": x, "y": y, "z": z * 1000, "height": h, "width": w, "tabOrder": z * 1000},
        "visual": visual_body,
    }


def make_textbox(x, y, w, h, z, paragraphs: list[dict], bg="#111827", border=True) -> dict:
    return wrap_visual(x, y, w, h, z, {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": paragraphs}}]},
        "visualContainerObjects": {
            "background": [{"properties": {"show": lit_bool(True), "color": solid_color(bg), "transparency": lit_num(0)}}],
            "border": [{"properties": {"show": lit_bool(border), "color": solid_color("#1E293B"), "radius": lit_num(8)}}],
            "visualHeader": [{"properties": {"show": lit_bool(False)}}],
        },
        "drillFilterOtherVisuals": True,
    })


def make_card(x, y, w, h, z, measure_name: str, display_title: str, accent_hex="#F8FAFC") -> dict:
    qref = f"fact_hourly_channel.{measure_name}"
    return wrap_visual(x, y, w, h, z, {
        "visualType": "card",
        "query": {
            "queryState": {
                "Values": {
                    "projections": [{"field": meas_field("fact_hourly_channel", measure_name), "queryRef": qref}]
                }
            }
        },
        "objects": {
            "labels": [{"properties": {"color": solid_color(accent_hex), "fontSize": lit_num(22)}}],
            "categoryLabels": [{"properties": {"show": lit_bool(True), "color": solid_color("#94A3B8"), "fontSize": lit_num(9)}}],
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit_bool(True), "text": lit_str(display_title), "fontColor": solid_color("#94A3B8"), "fontSize": lit_num(10)}}],
            "background": [{"properties": {"show": lit_bool(True), "color": solid_color("#111827")}}],
            "border": [{"properties": {"show": lit_bool(True), "color": solid_color("#1E293B"), "radius": lit_num(8)}}],
            "visualHeader": [{"properties": {"show": lit_bool(False)}}],
        },
        "drillFilterOtherVisuals": True,
    })


def make_slicer(x, y, w, h, z, table: str, col: str, title: str) -> dict:
    qref = f"{table}.{col}"
    return wrap_visual(x, y, w, h, z, {
        "visualType": "slicer",
        "query": {
            "queryState": {
                "Values": {
                    "projections": [{"field": col_field(table, col), "queryRef": qref, "active": True}]
                }
            }
        },
        "objects": {
            "data": [{"properties": {"mode": lit_str("Dropdown")}}],
            "header": [{"properties": {"show": lit_bool(True), "text": lit_str(title), "fontColor": solid_color("#94A3B8")}}],
            "items": [{"properties": {"fontColor": solid_color("#E2E8F0"), "background": solid_color("#1E293B")}}],
        },
        "visualContainerObjects": {
            "background": [{"properties": {"show": lit_bool(True), "color": solid_color("#111827")}}],
            "border": [{"properties": {"show": lit_bool(True), "color": solid_color("#1E293B"), "radius": lit_num(6)}}],
            "visualHeader": [{"properties": {"show": lit_bool(False)}}],
        },
        "drillFilterOtherVisuals": True,
    })


def make_chart(x, y, w, h, z, visual_type: str, title: str,
               cat_table: str, cat_col: str,
               y_measures: list[str],
               y2_measures: list[str] | None = None,
               sort_by_cat: bool = False,
               show_labels: bool = True) -> dict:
    query_state = {
        "Category": {
            "projections": [{"field": col_field(cat_table, cat_col), "queryRef": f"{cat_table}.{cat_col}", "active": True}]
        },
        "Y": {
            "projections": [{"field": meas_field("fact_hourly_channel", m), "queryRef": f"fact_hourly_channel.{m}"} for m in y_measures]
        },
    }
    if y2_measures:
        query_state["Y2"] = {
            "projections": [{"field": meas_field("fact_hourly_channel", m), "queryRef": f"fact_hourly_channel.{m}"} for m in y2_measures]
        }

    sort_def = {}
    if sort_by_cat:
        sort_def = {"sort": [{"field": col_field(cat_table, cat_col), "direction": "Ascending"}]}
    elif y_measures:
        sort_def = {"sort": [{"field": meas_field("fact_hourly_channel", y_measures[0]), "direction": "Descending"}]}

    return wrap_visual(x, y, w, h, z, {
        "visualType": visual_type,
        "query": {"queryState": query_state, "sortDefinition": sort_def},
        "objects": {
            "legend": [{"properties": {"show": lit_bool(True), "labelColor": solid_color("#CBD5E1"), "fontSize": lit_num(8.5)}}],
            "categoryAxis": [{"properties": {"labelColor": solid_color("#94A3B8"), "showAxisTitle": lit_bool(False)}}],
            "valueAxis": [{"properties": {"labelColor": solid_color("#94A3B8"), "gridlineColor": solid_color("#1E293B"), "showAxisTitle": lit_bool(False)}}],
            "labels": [{"properties": {"show": lit_bool(show_labels), "color": solid_color("#E2E8F0"), "fontSize": lit_num(8)}}],
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit_bool(True), "text": lit_str(title), "fontColor": solid_color("#F1F5F9"), "fontSize": lit_num(11)}}],
            "background": [{"properties": {"show": lit_bool(True), "color": solid_color("#111827")}}],
            "border": [{"properties": {"show": lit_bool(True), "color": solid_color("#1E293B"), "radius": lit_num(8)}}],
            "visualHeader": [{"properties": {"show": lit_bool(False)}}],
        },
        "drillFilterOtherVisuals": True,
    })


def make_table(x, y, w, h, z, title: str, cols: list[tuple[str, str]]) -> dict:
    return wrap_visual(x, y, w, h, z, {
        "visualType": "tableEx",
        "query": {
            "queryState": {
                "Values": {
                    "projections": [{"field": col_field(tbl, col), "queryRef": f"{tbl}.{col}"} for tbl, col in cols]
                }
            },
            "sortDefinition": {
                "sort": [{"field": col_field("fact_fraud_cases", "amount"), "direction": "Descending"}]
            },
        },
        "objects": {
            "grid": [{"properties": {"gridVertical": lit_bool(True), "gridVerticalColor": solid_color("#1E293B"), "gridHorizontal": lit_bool(True), "gridHorizontalColor": solid_color("#1E293B"), "outlineColor": solid_color("#1E293B"), "rowPadding": lit_num(3)}}],
            "columnHeaders": [{"properties": {"fontColor": solid_color("#CBD5E1"), "backColor": solid_color("#1E293B"), "fontSize": lit_num(9)}}],
            "values": [{"properties": {"fontColorPrimary": solid_color("#E2E8F0"), "backColorPrimary": solid_color("#111827"), "fontColorSecondary": solid_color("#CBD5E1"), "backColorSecondary": solid_color("#0F172A"), "fontSize": lit_num(9)}}],
            "total": [{"properties": {"totals": lit_bool(False)}}],
        },
        "visualContainerObjects": {
            "title": [{"properties": {"show": lit_bool(True), "text": lit_str(title), "fontColor": solid_color("#F1F5F9"), "fontSize": lit_num(11)}}],
            "background": [{"properties": {"show": lit_bool(True), "color": solid_color("#111827")}}],
            "border": [{"properties": {"show": lit_bool(True), "color": solid_color("#1E293B"), "radius": lit_num(8)}}],
            "visualHeader": [{"properties": {"show": lit_bool(False)}}],
        },
        "drillFilterOtherVisuals": True,
    })


def build_visuals() -> list[dict]:
    visuals = []
    z = 1

    header_paras = [
        {"textRuns": [{"value": "Mobile Money Fraud & Rule Flagging Gap Analysis", "textStyle": {"fontWeight": "bold", "fontSize": "18pt", "color": "#F8FAFC", "fontFamily": "Segoe UI"}}]},
        {"textRuns": [{"value": "Evaluasi Deteksi Fraud & Celah Aturan Flagging pada Ekosistem Mobile Money (Step 1–743 | 31 Hari Simulasi | 6.362.620 Transaksi)", "textStyle": {"fontSize": "9.5pt", "color": "#94A3B8", "fontFamily": "Segoe UI"}}]},
    ]
    visuals.append(make_textbox(18, 12, 1080, 74, z, header_paras)); z += 1

    visuals.append(make_slicer(1110, 12, 190, 74, z, "dim_channel", "type", "Tipe Kanal")); z += 1
    visuals.append(make_slicer(1310, 12, 190, 74, z, "dim_step", "time_period", "Periode Waktu")); z += 1
    visuals.append(make_slicer(1510, 12, 190, 74, z, "dim_amount_tier", "tier_short", "Tier Nominal")); z += 1
    visuals.append(make_slicer(1710, 12, 192, 74, z, "dim_step", "week_label", "Minggu")); z += 1

    visuals.append(make_card(18, 98, 366, 108, z, "Total Transaksi", "Total Transaksi", "#38BDF8")); z += 1
    visuals.append(make_card(397, 98, 366, 108, z, "Total Kasus Fraud", "Total Kasus Fraud", "#EF4444")); z += 1
    visuals.append(make_card(776, 98, 366, 108, z, "Nilai Fraud (Miliar)", "Nilai Transaksi Fraud", "#F59E0B")); z += 1
    visuals.append(make_card(1155, 98, 366, 108, z, "Recall Aturan Eksisting (%)", "Recall Aturan Flagging", "#EF4444")); z += 1
    visuals.append(make_card(1534, 98, 368, 108, z, "Fraud Lolos Deteksi", "Kasus Fraud Lolos Deteksi", "#818CF8")); z += 1

    visuals.append(make_chart(
        18, 218, 742, 340, z, "lineClusteredColumnComboChart",
        "Tren Harian (Hari 1–31): Volume Transaksi & Tingkat Fraud (%)",
        "dim_step", "day", ["Total Transaksi"], ["Tingkat Fraud (%)"], sort_by_cat=True, show_labels=False
    )); z += 1

    visuals.append(make_chart(
        774, 218, 560, 340, z, "clusteredBarChart",
        "Konsentrasi Fraud per Kanal: Kasus Fraud vs Terdeteksi",
        "dim_channel", "type", ["Total Kasus Fraud", "Kasus Terdeteksi (Flagged)"], sort_by_cat=False, show_labels=True
    )); z += 1

    visuals.append(make_chart(
        1348, 218, 554, 340, z, "lineClusteredColumnComboChart",
        "Pola Jam (00–23): Volume Transaksi vs Tingkat Fraud (%)",
        "dim_step", "hour_of_day", ["Total Transaksi"], ["Tingkat Fraud (%)"], sort_by_cat=True, show_labels=False
    )); z += 1

    visuals.append(make_chart(
        18, 570, 560, 344, z, "clusteredColumnChart",
        "Celah Deteksi per Tier Nominal: Fraud vs Terdeteksi",
        "dim_amount_tier", "tier_short", ["Total Kasus Fraud", "Kasus Terdeteksi (Flagged)"], sort_by_cat=True, show_labels=True
    )); z += 1

    visuals.append(make_chart(
        592, 570, 562, 344, z, "lineClusteredColumnComboChart",
        "Nilai Fraud Lolos (Miliar) & Tingkat Fraud (%) per Tier",
        "dim_amount_tier", "tier_short", ["Nilai Fraud Lolos (Miliar)"], ["Tingkat Fraud (%)"], sort_by_cat=True, show_labels=True
    )); z += 1

    visuals.append(make_table(
        1168, 570, 734, 344, z,
        "Kasus Fraud Nilai Tertinggi & Status Flagging",
        [
            ("fact_fraud_cases", "step"),
            ("fact_fraud_cases", "type"),
            ("fact_fraud_cases", "nameOrig"),
            ("fact_fraud_cases", "amount"),
            ("fact_fraud_cases", "oldbalanceOrg"),
            ("fact_fraud_cases", "newbalanceOrig"),
            ("fact_fraud_cases", "detection_outcome"),
        ],
    )); z += 1

    insight_paras = [
        {"textRuns": [{"value": "Temuan Utama & Rekomendasi Strategis", "textStyle": {"fontWeight": "bold", "fontSize": "10.5pt", "color": "#38BDF8", "fontFamily": "Segoe UI"}}]},
        {"textRuns": [{"value": "• Celah Recall 99,81%: ", "textStyle": {"fontWeight": "bold", "fontSize": "9pt", "color": "#F8FAFC", "fontFamily": "Segoe UI"}},
                       {"value": "Aturan isFlaggedFraud hanya menangkap 16 dari 8.213 kasus fraud (recall 0,19%; 0,65% nilai fraud) dan 100% fraud terpusat di kanal TRANSFER (4.097) & CASH_OUT (4.116).", "textStyle": {"fontSize": "9pt", "color": "#CBD5E1", "fontFamily": "Segoe UI"}}]},
        {"textRuns": [{"value": "• Pola Pengurasan Saldo & Jam Sepi: ", "textStyle": {"fontWeight": "bold", "fontSize": "9pt", "color": "#F8FAFC", "fontFamily": "Segoe UI"}},
                       {"value": "Sebanyak 97,55% kasus fraud (8.012 kasus) mengosongkan saldo awal; tingkat fraud melonjak menjadi 4,62% pada jam 00–05 (puncak 22,08% di jam 03:00) dan 86,76% nilai fraud ada di tier 1M–10M.", "textStyle": {"fontSize": "9pt", "color": "#CBD5E1", "fontFamily": "Segoe UI"}}]},
        {"textRuns": [{"value": "• Rekomendasi Aturan Multi-Sinyal: ", "textStyle": {"fontWeight": "bold", "fontSize": "9pt", "color": "#F8FAFC", "fontFamily": "Segoe UI"}},
                       {"value": "Terapkan penyaringan rasio pengurasan saldo penuh (oldbalanceOrg == amount pada TRANSFER & CASH_OUT) serta pengawasan khusus jam dini hari—meningkatkan recall menjadi 97,50% (8.008 kasus).", "textStyle": {"fontSize": "9pt", "color": "#CBD5E1", "fontFamily": "Segoe UI"}}]},
    ]
    visuals.append(make_textbox(18, 926, 1236, 142, z, insight_paras)); z += 1

    context_paras = [
        {"textRuns": [{"value": "Konteks Data, Definisi & Batasan", "textStyle": {"fontWeight": "bold", "fontSize": "10.5pt", "color": "#10B981", "fontFamily": "Segoe UI"}}]},
        {"textRuns": [{"value": "• Cakupan: 6.362.620 transaksi lintas 743 step jam (31 hari simulasi; 0 nilai kosong & 0 duplikat). Nilai fraud tercatat 12,06 Miliar (1,05% dari total volume 1.144,39 Miliar).", "textStyle": {"fontSize": "8.5pt", "color": "#CBD5E1", "fontFamily": "Segoe UI"}}]},
        {"textRuns": [{"value": "• Definisi: isFraud menandai transaksi penipuan terkonfirmasi; isFlaggedFraud menandai aturan ambang TRANSFER >200K (hanya 16 kasus aktif, disertai 16 CASH_OUT nominal 0,0 berpasangan).", "textStyle": {"fontSize": "8.5pt", "color": "#CBD5E1", "fontFamily": "Segoe UI"}}]},
        {"textRuns": [{"value": "• Batasan: Asosiasi bersifat deskriptif (non-kausal); data simulasi tanpa tanggal kalender maupun unit mata uang eksplisit; saldo merchant (M...) tercatat 0,0.", "textStyle": {"fontSize": "8.5pt", "color": "#94A3B8", "fontFamily": "Segoe UI"}}]},
    ]
    visuals.append(make_textbox(1268, 926, 634, 142, z, context_paras)); z += 1

    return visuals


def main():
    if RPT_DIR.exists():
        shutil.rmtree(RPT_DIR)
    SM_DIR.mkdir(parents=True, exist_ok=True)
    VISUALS_DIR.mkdir(parents=True, exist_ok=True)
    RES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. .pbip
    pbip = {
        "version": "1.0",
        "artifacts": [{"report": {"path": f"{PROJECT_NAME}.Report"}}],
        "settings": {"enableAutoRecovery": True},
    }
    (PBI_DIR / f"{PROJECT_NAME}.pbip").write_text(json.dumps(pbip, indent=2), encoding="utf-8")

    # 2. SemanticModel
    (SM_DIR / "definition.pbism").write_text(json.dumps({"version": "1.0", "settings": {}}, indent=2), encoding="utf-8")
    (SM_DIR / "model.bim").write_text(json.dumps(build_model_bim(), indent=2, ensure_ascii=False), encoding="utf-8")
    (SM_DIR / ".platform").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "SemanticModel", "displayName": PROJECT_NAME},
        "config": {"version": "2.0", "logicalId": str(uuid.uuid4())},
    }, indent=2), encoding="utf-8")

    # 3. Native PBIR Report
    (RPT_DIR / "definition.pbir").write_text(json.dumps({
        "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{PROJECT_NAME}.SemanticModel"}, "byConnection": None},
    }, indent=2), encoding="utf-8")
    (RPT_DIR / ".platform").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": PROJECT_NAME},
        "config": {"version": "2.0", "logicalId": str(uuid.uuid4())},
    }, indent=2), encoding="utf-8")

    shutil.copyfile(PBI_DIR / "theme_dark_executive.json", RES_DIR / "theme_dark_executive.json")

    (DEF_DIR / "version.json").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
        "version": "2.0.0",
    }, indent=2), encoding="utf-8")

    (DEF_DIR / "report.json").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.4.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": "CY24SU10", "type": "SharedResources"},
            "customTheme": {"name": "theme_dark_executive.json", "type": "RegisteredResources"},
        },
        "resourcePackages": [{
            "name": "RegisteredResources",
            "type": "RegisteredResources",
            "items": [{"name": "theme_dark_executive.json", "path": "theme_dark_executive.json", "type": "CustomTheme"}],
        }],
        "linguisticSchemaSyncVersion": 2,
    }, indent=2), encoding="utf-8")

    (PAGES_DIR / "pages.json").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
        "pageOrder": [PAGE_ID],
        "activePageName": PAGE_ID,
    }, indent=2), encoding="utf-8")

    (PAGE_DIR / "page.json").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
        "name": PAGE_ID,
        "displayName": "Fraud & Flagging Gap Overview",
        "displayOption": "FitToPage",
        "height": 1080,
        "width": 1920,
        "objects": {
            "background": [{"properties": {"color": solid_color("#0B1120"), "transparency": lit_num(0)}}],
            "outspace": [{"properties": {"color": solid_color("#0B1120"), "transparency": lit_num(0)}}],
        },
    }, indent=2), encoding="utf-8")

    for v in build_visuals():
        vdir = VISUALS_DIR / v["name"]
        vdir.mkdir(parents=True, exist_ok=True)
        (vdir / "visual.json").write_text(json.dumps(v, indent=2, ensure_ascii=False), encoding="utf-8")

    print("Generated pure PBIR Power BI Project (.pbip) at:", PBI_DIR / f"{PROJECT_NAME}.pbip")


if __name__ == "__main__":
    main()
