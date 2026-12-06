"""Analysis History page: search, filter, sort, inspect details, delete, and clear history."""

from __future__ import annotations

import streamlit as st

from src.database import clear_all_analyses, delete_analysis, get_analysis_by_id, list_analyses
from src.risk_engine import format_timestamp_label
from src.ui.components import (
    render_analysis_result_view,
    render_page_title,
    render_themed_table,
    render_top_header,
    require_authentication,
)
from src.ui.dashboard import render_empty_analytics_state


def render_history_page(theme: dict[str, str]) -> None:
    """Render searchable, filterable privacy-protected Analysis History scoped to the signed-in user."""
    user = require_authentication("Analysis History")
    render_top_header(theme, show_brand=True)
    render_page_title(
        "Analysis History",
        "Search, filter, inspect, and manage your saved privacy-protected call analysis records.",
        "history",
        theme,
    )

    all_records = list_analyses(sort_by="newest", username=user["username"])
    if not all_records:
        render_empty_analytics_state(
            theme,
            "No Saved Analysis History",
            "Once you analyze a recorded call, its privacy-protected assessment, score, and "
            "downloadable PDF report will remain persisted here across restarts.",
            key_prefix="hist",
        )
        return

    c_search, c_risk, c_sort = st.columns([2.2, 1.1, 1.2], gap="medium")
    with c_search:
        search_q = st.text_input(
            "Search records",
            placeholder="Search by Analysis ID, filename, call type, or protected transcript...",
            key="hist_search_input",
        )
    with c_risk:
        risk_filter = st.selectbox(
            "Risk Category",
            options=["All", "Low Risk", "Medium Risk", "High Risk"],
            key="hist_risk_filter",
        )
    with c_sort:
        sort_choice = st.selectbox(
            "Sort Order",
            options=[
                ("newest", "Date (Newest First)"),
                ("oldest", "Date (Oldest First)"),
                ("highest_risk", "Risk Score (Highest First)"),
                ("lowest_risk", "Risk Score (Lowest First)"),
            ],
            format_func=lambda item: item[1],
            key="hist_sort_select",
        )[0]

    filtered = list_analyses(
        search_query=search_q,
        risk_filter=risk_filter,
        sort_by=sort_choice,
        username=user["username"],
    )

    if not filtered:
        st.warning("No saved analysis records match your current search or filter criteria.")
        return

    table_rows = [
        {
            "Analysis ID": r["id"],
            "File / Identifier": r["filename"],
            "Analysis Date": format_timestamp_label(r["created_at"]),
            "Risk Score": f"{r['risk_score']} / 100",
            "Classification": r["risk_classification"],
            "Call Type": r["call_type"],
            "Status": r.get("analysis_status", "Completed"),
        }
        for r in filtered
    ]
    render_themed_table(table_rows, theme)

    st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)

    options_map = {
        f"{r['id']} — {r['filename']} ({r['risk_classification']}, {r['risk_score']}/100)": r["id"]
        for r in filtered
    }
    labels = list(options_map.keys())
    default_idx = 0
    target_id = st.session_state.pop("hist_target_id", None)
    if target_id:
        for i, lbl in enumerate(labels):
            if options_map[lbl] == target_id:
                default_idx = i
                break

    col_sel, col_del, col_clr_all = st.columns([2.9, 1.05, 1.05], vertical_alignment="bottom")
    with col_sel:
        selected_label = st.selectbox(
            "Inspect Analysis Details",
            options=labels,
            index=default_idx,
            key="hist_inspect_select",
        )
        selected_id = options_map[selected_label]

    with col_del:
        if st.button("Delete Record", key="hist_delete_btn", use_container_width=True):
            st.session_state["confirm_delete_id"] = selected_id
            st.session_state["confirm_hist_clear_all"] = False

    with col_clr_all:
        if st.button("Clear History", key="hist_clear_all_btn", use_container_width=True):
            st.session_state["confirm_hist_clear_all"] = True
            st.session_state["confirm_delete_id"] = None

    if st.session_state.get("confirm_delete_id") == selected_id:
        st.warning(f"Confirm deletion of analysis record `{selected_id}`? This action cannot be undone.")
        cd1, cd2, _ = st.columns([1.0, 1.0, 3.0])
        with cd1:
            if st.button("Confirm Delete", key="hist_confirm_del_btn", type="primary", use_container_width=True):
                delete_analysis(selected_id, username=user["username"])
                st.session_state["confirm_delete_id"] = None
                if (st.session_state.get("last_analysis_record") or {}).get("id") == selected_id:
                    st.session_state["last_analysis_record"] = None
                st.success(f"Deleted `{selected_id}`.")
                st.rerun()
        with cd2:
            if st.button("Cancel", key="hist_cancel_del_btn", use_container_width=True):
                st.session_state["confirm_delete_id"] = None
                st.rerun()

    if st.session_state.get("confirm_hist_clear_all"):
        st.warning("Confirm clearing ALL saved analysis history? This permanently removes all your records from SQLite.")
        ca1, ca2, _ = st.columns([1.15, 1.0, 2.85])
        with ca1:
            if st.button("Confirm Clear All", key="hist_confirm_clear_btn", type="primary", use_container_width=True):
                removed = clear_all_analyses(username=user["username"])
                st.session_state["confirm_hist_clear_all"] = False
                st.session_state["last_analysis_record"] = None
                st.success(f"Cleared {removed} analysis record(s).")
                st.rerun()
        with ca2:
            if st.button("Cancel", key="hist_cancel_clear_btn", use_container_width=True):
                st.session_state["confirm_hist_clear_all"] = False
                st.rerun()

    selected_record = get_analysis_by_id(selected_id, username=user["username"])
    if selected_record:
        st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)
        render_analysis_result_view(selected_record, theme, key_prefix="hist_detail")
