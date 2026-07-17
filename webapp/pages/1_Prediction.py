"""Streamlit page for single and batch house-price predictions."""

import pandas as pd
import streamlit as st

from api_client import APIError, predict
from config import FEATURES


NUMERIC_FEATURES = [
    "OverallQual",
    "GrLivArea",
    "GarageCars",
    "GarageArea",
    "TotalBsmtSF",
    "FullBath",
    "YearBuilt",
    "TotRmsAbvGrd",
    "LotArea",
    "WoodDeckSF",
]


st.set_page_config(
    page_title="House Price Prediction",
    page_icon="🏠",
    layout="wide",
)

st.title("🏠 House Price Prediction")

st.write(
    "Enter the information for one house or upload a CSV file "
    "to predict several house prices."
)

single_tab, batch_tab = st.tabs(
    ["Single Prediction", "Batch Prediction"]
)


# ---------single prediction

with single_tab:
    st.subheader("Enter house information")

    with st.form("single_prediction_form"):
        left_column, right_column = st.columns(2)

        with left_column:
            overall_qual = st.number_input(
                "Overall Quality",
                min_value=1,
                max_value=10,
                value=5,
                step=1,
            )

            gr_liv_area = st.number_input(
                "Living Area",
                min_value=1.0,
                value=1500.0,
                step=10.0,
            )

            garage_cars = st.number_input(
                "Garage Capacity",
                min_value=0,
                value=1,
                step=1,
            )

            garage_area = st.number_input(
                "Garage Area",
                min_value=0.0,
                value=400.0,
                step=10.0,
            )

            total_bsmt_sf = st.number_input(
                "Basement Area",
                min_value=0.0,
                value=800.0,
                step=10.0,
            )

            full_bath = st.number_input(
                "Full Bathrooms",
                min_value=0,
                value=1,
                step=1,
            )

            year_built = st.number_input(
                "Year Built",
                min_value=1800,
                max_value=2100,
                value=2000,
                step=1,
            )

            tot_rms_abv_grd = st.number_input(
                "Rooms Above Ground",
                min_value=1,
                value=6,
                step=1,
            )

        with right_column:
            lot_area = st.number_input(
                "Lot Area",
                min_value=1.0,
                value=8000.0,
                step=100.0,
            )

            wood_deck_sf = st.number_input(
                "Wood Deck Area",
                min_value=0.0,
                value=0.0,
                step=10.0,
            )

            neighborhood = st.selectbox(
                "Neighborhood",
                [
                    "NAmes",
                    "CollgCr",
                    "OldTown",
                    "Edwards",
                    "Somerst",
                    "Gilbert",
                    "NridgHt",
                    "Sawyer",
                    "NWAmes",
                    "SawyerW",
                    "BrkSide",
                    "Crawfor",
                    "Mitchel",
                    "NoRidge",
                    "Timber",
                    "IDOTRR",
                    "ClearCr",
                    "StoneBr",
                    "SWISU",
                    "MeadowV",
                    "Blmngtn",
                    "BrDale",
                    "Veenker",
                    "NPkVill",
                    "Blueste",
                ],
            )

            ms_zoning = st.selectbox(
                "Zoning Classification",
                ["RL", "RM", "FV", "RH", "C (all)"],
            )

            house_style = st.selectbox(
                "House Style",
                [
                    "1Story",
                    "2Story",
                    "1.5Fin",
                    "1.5Unf",
                    "2.5Fin",
                    "2.5Unf",
                    "SFoyer",
                    "SLvl",
                ],
            )

            central_air = st.selectbox(
                "Central Air",
                ["Y", "N"],
            )

            kitchen_qual = st.selectbox(
                "Kitchen Quality",
                ["Ex", "Gd", "TA", "Fa"],
            )

        submitted = st.form_submit_button(
            "Predict House Price",
            use_container_width=True,
        )

    if submitted:
        house = {
            "OverallQual": overall_qual,
            "GrLivArea": gr_liv_area,
            "GarageCars": garage_cars,
            "GarageArea": garage_area,
            "TotalBsmtSF": total_bsmt_sf,
            "FullBath": full_bath,
            "YearBuilt": year_built,
            "TotRmsAbvGrd": tot_rms_abv_grd,
            "LotArea": lot_area,
            "WoodDeckSF": wood_deck_sf,
            "Neighborhood": neighborhood,
            "MSZoning": ms_zoning,
            "HouseStyle": house_style,
            "CentralAir": central_air,
            "KitchenQual": kitchen_qual,
        }

        try:
            with st.spinner("Calculating prediction..."):
                response = predict([house], source="webapp")

            prediction_item = response["predictions"][0]
            predicted_price = prediction_item["prediction"]

            st.success(
                f"Estimated house price: ${predicted_price:,.2f}"
            )

            result = {
                **prediction_item["features"],
                "Prediction": predicted_price,
                "ModelVersion": prediction_item["model_version"],
            }

            st.dataframe(
                pd.DataFrame([result]),
                use_container_width=True,
                hide_index=True,
            )

        except APIError as exc:
            st.error(str(exc))

        except (KeyError, IndexError, TypeError) as exc:
            st.error(f"Unexpected API response: {exc}")


# ---------Batch prediction

with batch_tab:
    st.subheader("Upload a CSV file")

    st.write(
        "The CSV file must contain the following columns:"
    )

    st.code("\n".join(FEATURES))

    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=["csv"],
    )

    if uploaded_file is not None:
        try:
            dataframe = pd.read_csv(uploaded_file)
        except Exception as exc:
            st.error(f"Could not read the CSV file: {exc}")
        else:
            st.write("File preview")

            st.dataframe(
                dataframe.head(20),
                use_container_width=True,
                hide_index=True,
            )

            missing_columns = [
                feature
                for feature in FEATURES
                if feature not in dataframe.columns
            ]

            if missing_columns:
                st.error(
                    "Missing required columns: "
                    + ", ".join(missing_columns)
                )

            elif dataframe.empty:
                st.warning("The uploaded CSV file is empty.")

            else:
                extra_columns = [
                    column
                    for column in dataframe.columns
                    if column not in FEATURES
                ]

                if extra_columns:
                    st.info(
                        "These extra columns will be ignored: "
                        + ", ".join(extra_columns)
                    )

                if st.button(
                    "Predict Uploaded Houses",
                    use_container_width=True,
                ):
                    prediction_data = dataframe[FEATURES].copy()

                    try:
                        for column in NUMERIC_FEATURES:
                            prediction_data[column] = pd.to_numeric(
                                prediction_data[column],
                                errors="raise",
                            )
                    except (TypeError, ValueError) as exc:
                        st.error(
                            "A numeric column contains an invalid value: "
                            f"{exc}"
                        )
                    else:
                        houses = prediction_data.to_dict(
                            orient="records"
                        )

                        try:
                            with st.spinner(
                                "Calculating batch predictions..."
                            ):
                                response = predict(
                                    houses,
                                    source="webapp",
                                )

                            results = []

                            for item in response["predictions"]:
                                results.append(
                                    {
                                        **item["features"],
                                        "Prediction": item["prediction"],
                                        "ModelVersion": (
                                            item["model_version"]
                                        ),
                                    }
                                )

                            results_dataframe = pd.DataFrame(results)

                            st.success(
                                f"{len(results_dataframe)} predictions "
                                "completed successfully."
                            )

                            st.dataframe(
                                results_dataframe,
                                use_container_width=True,
                                hide_index=True,
                            )

                            st.download_button(
                                "Download Predictions",
                                data=results_dataframe.to_csv(
                                    index=False
                                ),
                                file_name=(
                                    "house_price_predictions.csv"
                                ),
                                mime="text/csv",
                                use_container_width=True,
                            )

                        except APIError as exc:
                            st.error(str(exc))

                        except (KeyError, TypeError) as exc:
                            st.error(
                                f"Unexpected API response: {exc}"
                            )
