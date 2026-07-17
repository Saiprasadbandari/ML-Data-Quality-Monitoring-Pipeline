"""Streamlit page for viewing past house-price predictions."""

from datetime import datetime, time

import pandas as pd
import streamlit as st

from api_client import APIError, get_past_predictions


st.set_page_config(
    page_title="Past Predictions",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Past Predictions")

st.write(
    "Filter and view predictions previously saved by the FastAPI service."
)

left_column, middle_column, right_column = st.columns(3)

with left_column:
    start_date = st.date_input(
        "Start date",
        value=None,
    )

with middle_column:
    end_date = st.date_input(
        "End date",
        value=None,
    )

with right_column:
    source = st.selectbox(
        "Prediction source",
        ["all", "webapp", "scheduled"],
    )

limit = st.number_input(
    "Maximum number of results",
    min_value=1,
    max_value=1000,
    value=100,
    step=1,
)

load_predictions = st.button(
    "Load Predictions",
    use_container_width=True,
)

if load_predictions:
    start_datetime = None
    end_datetime = None

    if start_date is not None:
        start_datetime = datetime.combine(
            start_date,
            time.min,
        ).isoformat()

    if end_date is not None:
        end_datetime = datetime.combine(
            end_date,
            time.max,
        ).isoformat()

    try:
        with st.spinner("Loading predictions..."):
            predictions = get_past_predictions(
                source=source,
                start_date=start_datetime,
                end_date=end_datetime,
                limit=int(limit),
            )

        if not predictions:
            st.info("No predictions found for the selected filters.")

        else:
            rows = []

            for prediction in predictions:
                rows.append(
                    {
                        "Id": prediction["id"],
                        "CreatedAt": prediction["created_at"],
                        "Prediction": prediction["prediction"],
                        "ModelVersion": prediction["model_version"],
                        "Source": prediction["source"],
                        **prediction["features"],
                    }
                )

            results_dataframe = pd.DataFrame(rows)

            st.success(
                f"{len(results_dataframe)} predictions found."
            )

            st.dataframe(
                results_dataframe,
                use_container_width=True,
                hide_index=True,
            )

            st.download_button(
                "Download Results",
                data=results_dataframe.to_csv(index=False),
                file_name="past_predictions.csv",
                mime="text/csv",
                use_container_width=True,
            )

    except APIError as exc:
        st.error(str(exc))

    except (KeyError, TypeError) as exc:
        st.error(f"Unexpected API response: {exc}")
