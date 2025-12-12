import streamlit as st
import pandas as pd
import joblib

# Load trained model + encoder
pipeline = joblib.load("xgb_multiclass_pipeline.joblib")
label_encoder = joblib.load("label_encoder.joblib")

required_cols = list(pipeline.named_steps["preprocessor"]
                      .transformers_[0][2])  # Scaler column list

st.title("EPDS Prediction App")

uploaded_file = st.file_uploader("Upload CSV with correct feature columns:", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)

    st.subheader("Uploaded Data Preview")
    st.dataframe(df.head())

    # Validation Check
    missing = [col for col in required_cols if col not in df.columns]
    extra = [col for col in df.columns if col not in required_cols]

    if missing:
        st.error(f"❌ Missing required columns: {missing}")
    else:
        # Ensure correct ordering
        df = df[required_cols]

        # Predict
        pred = pipeline.predict(df)
        pred_labels = label_encoder.inverse_transform(pred)

        df["Predicted_Class"] = pred_labels

        st.subheader("Prediction Results")
        st.dataframe(df)

        # Download Output
        st.download_button(
            label="Download Results as CSV",
            data=df.to_csv(index=False),
            file_name="EPDS_Predictions.csv",
            mime="text/csv"
        )

        # Show distribution
        st.write("Prediction Distribution:")
        st.write(df["Predicted_Class"].value_counts())


