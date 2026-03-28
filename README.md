# AI-Assisted Data Wrangler & Visualizer

## Project Overview
This Streamlit-based web application was developed as part of the coursework for the "Data Wrangling and visualization (5COSC038C)" module. The application facilitates the ingestion of various dataset formats (CSV, Excel, JSON, TXT, TSV), performs comprehensive data cleaning operations, provides dynamic data visualization capabilities, and exports the processed data alongside a detailed transformation audit trail.

## Core Functionalities
* **Data Ingestion & Profiling:** Supports multiple file formats and provides initial exploratory data analysis (EDA), including row/column counts and missing value detection.
* **Data Cleaning & Preprocessing:** Features missing value imputation (Mean, Median, Mode), data type conversion, outlier detection and handling using the Interquartile Range (IQR) method, and feature scaling/normalization (Min-Max, Z-Score).
* **Dynamic Visualization:** Integrates the Plotly library to dynamically generate a variety of statistical charts (Histograms, Bar Charts, Scatter Plots, Box Plots, and Correlation Heatmaps).
* **Export & Audit:** Enables the extraction of the cleaned dataset and automatically generates a chronological transformation report (Audit Trail) with precise timestamps to ensure data provenance and reproducibility.

## Installation and Execution Instructions
1. Ensure that Python is installed on your local machine.
2. Install the necessary dependencies from the `requirements.txt` file by executing the following command in your terminal:
   `pip install -r requirements.txt`
3. Launch the application by running:
   `streamlit run app.py`

## Authors
* [Orifov O'tkirbek / 00018321]
* [Xamidov Doniyorbek / 00018273]


## Deplotion Link
https://data-wrangling-coursework-nuwbd8s6aq4n2jfp74xpgt.streamlit.app/

## Git Link Repository Link
https://github.com/xdl22/data-wrangling-coursework
