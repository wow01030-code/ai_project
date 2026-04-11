import streamlit as st

from calculator import dual_chart_labels, run_dual_compound_comparison, run_single_compound
from compound_charts import (
    dual_compound_dataframe,
    make_compound_growth_chart,
    make_dual_compound_chart,
    single_compound_dataframe,
)
import finance_ui as ui

ui.init_session_state()
ui.render_page_title()
ui.render_sidebar()

initial_principal, annual_contribution, dual_mode, rate, years = ui.render_main_inputs()

if ui.calculation_triggered():
    if dual_mode:
        ra = st.session_state.compare_rate_a_pct
        rb = st.session_state.compare_rate_b_pct
        la = st.session_state.compare_label_a
        lb = st.session_state.compare_label_b
        if ra is None or rb is None or la is None or lb is None:
            ui.error_dual_rates_not_ready()
        else:
            d = run_dual_compound_comparison(
                initial_principal, annual_contribution, ra, rb, years
            )
            chart_label_a, chart_label_b = dual_chart_labels(la, ra, lb, rb)
            ui.show_dual_settlement(d, la, lb, ra, rb)
            ui.show_dual_gap_info(d, years)
            df_dual = dual_compound_dataframe(d.year_list, d.amount_a, d.amount_b)
            fig = make_dual_compound_chart(
                df_dual,
                chart_label_a,
                chart_label_b,
                gap_at_10=d.gap_at_10,
                horizon_years=years,
                gap_at_horizon=d.gap_at_horizon,
            )
            ui.show_plotly_chart(fig)
    else:
        s = run_single_compound(
            initial_principal, annual_contribution, rate, years
        )
        ui.show_single_settlement(s, rate)
        df = single_compound_dataframe(s.year_list, s.amount_list)
        fig = make_compound_growth_chart(df)
        ui.show_plotly_chart(fig)
