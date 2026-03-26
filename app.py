import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# --- SETTINGS ---
st.set_page_config(page_title="Data Wrangler Pro", layout="wide")

if 'df' not in st.session_state:
    st.session_state.df = None
if 'history' not in st.session_state:
    st.session_state.history = []

# --- SIDEBAR ---
st.sidebar.title("🚀 Data Studio 3000")
page = st.sidebar.radio("Navigate:", ["Page A: Upload", "Page B: Cleaning", "Page C: Viz", "Page D: Export"])

# --- PAGE A: UPLOAD ---
if page == "Page A: Upload":
    st.title("📂 Upload & Profile")
    
    # Updated to include .txt and .tsv
    uploaded_file = st.file_uploader("Upload Data", type=['csv', 'xlsx', 'json', 'txt', 'tsv'])
    
    # Special handling for Text files (Separator choice)
    separator = ","
    if uploaded_file and (uploaded_file.name.endswith('.txt') or uploaded_file.name.endswith('.tsv')):
        separator = st.selectbox("Select the separator for your text file:", [",", "Tab (\\t)", ";", "|"])
        if separator == "Tab (\\t)": separator = "\t"

    if uploaded_file:
        try:
            if uploaded_file.name.endswith('.csv'):
                st.session_state.df = pd.read_csv(uploaded_file)
            elif uploaded_file.name.endswith('.xlsx'):
                st.session_state.df = pd.read_excel(uploaded_file)
            elif uploaded_file.name.endswith('.json'):
                st.session_state.df = pd.read_json(uploaded_file)
            elif uploaded_file.name.endswith(('.txt', '.tsv')):
                st.session_state.df = pd.read_csv(uploaded_file, sep=separator)
            
            st.success(f"Successfully loaded: {uploaded_file.name}")
        except Exception as e:
            st.error(f"Error loading file: {e}")

    if st.session_state.df is not None:
        df = st.session_state.df
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Rows", df.shape[0])
        c2.metric("Total Columns", df.shape[1])
        c3.metric("Missing Values", df.isnull().sum().sum())
        
        st.subheader("Data Preview (First 10 Rows)")
        st.dataframe(df.head(10), use_container_width=True)

# --- PAGE B: CLEANING (ADVANCED) ---
elif page == "Page B: Cleaning":
    st.title("🛠️ Cleaning Studio")
    if st.session_state.df is not None:
        df = st.session_state.df
        
        # --- MISSING VALUES (IMPUTATION) ---
        st.subheader("Handle Missing Values (Imputation)")
        
        # FIXED: Now uses df.columns instead of hard-coded ["Age", "Fare"]
        col_to_fix = st.selectbox("Select column to repair:", df.columns)
        method = st.radio("Choose Imputation Method:", ["Median", "Mean (Average)", "Mode (Most Common)"])
        
        if st.button("Apply Repair"):
            if method == "Median":
                val = df[col_to_fix].median()
                st.session_state.df[col_to_fix] = df[col_to_fix].fillna(val)
                st.session_state.history.append(f"Imputed missing {col_to_fix} with Median: {val}")
                st.success(f"✅ Success! Fixed {col_to_fix} using Median.")
            elif method == "Mean (Average)":
                val = df[col_to_fix].mean()
                st.session_state.df[col_to_fix] = df[col_to_fix].fillna(val)
                st.session_state.history.append(f"Imputed missing {col_to_fix} with Mean: {val:.2f}")
                st.success(f"✅ Success! Fixed {col_to_fix} using Mean.")
            elif method == "Mode (Most Common)":
                val = df[col_to_fix].mode()[0]
                st.session_state.df[col_to_fix] = df[col_to_fix].fillna(val)
                st.session_state.history.append(f"Imputed missing {col_to_fix} with Mode: {val}")
                st.success(f"✅ Success! Fixed {col_to_fix} using Mode.")

        # --- DATA TYPE CONVERSION ---
        st.subheader("🔄 Data Type Conversion")
        col_to_convert = st.selectbox("Select column to convert:", df.columns, key="convert_box")
        target_type = st.radio("Convert to:", ["Numeric (Float/Int)", "String (Object)", "Datetime"])
        
        if st.button("Convert Data Type"):
            try:
                if target_type == "Numeric (Float/Int)":
                    st.session_state.df[col_to_convert] = pd.to_numeric(df[col_to_convert], errors='coerce')
                elif target_type == "String (Object)":
                    st.session_state.df[col_to_convert] = df[col_to_convert].astype(str)
                elif target_type == "Datetime":
                    st.session_state.df[col_to_convert] = pd.to_datetime(df[col_to_convert], errors='coerce')
                st.session_state.history.append(f"Converted {col_to_convert} to {target_type}")
                st.success(f"✅ Successfully converted {col_to_convert} to {target_type}!")
            except Exception as e:
                st.error(f"Error: {e}")

        # --- OUTLIER DETECTION (IQR Method) ---
        st.subheader("🚨 Outlier Detection (IQR Method)")
        
        # FIXED: Filters for only numeric columns so it doesn't crash
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        
        if numeric_cols:
            outlier_col = st.selectbox("Select Numeric Column for Outliers:", numeric_cols)
            
            Q1 = df[outlier_col].quantile(0.25)
            Q3 = df[outlier_col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = df[(df[outlier_col] < lower_bound) | (df[outlier_col] > upper_bound)]
            st.write(f"Detected **{len(outliers)}** outliers in {outlier_col}.")
            
            outlier_action = st.radio("Choose Action:", ["Remove Outliers", "Cap Values (to Bounds)"])
            
            if st.button("Apply Outlier Fix"):
                if outlier_action == "Remove Outliers":
                    st.session_state.df = df[(df[outlier_col] >= lower_bound) & (df[outlier_col] <= upper_bound)]
                    st.session_state.history.append(f"Removed {len(outliers)} outliers from {outlier_col}")
                    st.success(f"✅ Success! {len(outliers)} rows removed.")
                elif outlier_action == "Cap Values (to Bounds)":
                    st.session_state.df[outlier_col] = df[outlier_col].clip(lower=lower_bound, upper=upper_bound)
                    st.session_state.history.append(f"Capped outliers in {outlier_col}")
                    st.success(f"✅ Success! Values capped at bounds.")
        else:
            st.warning("No numeric columns available for outlier detection.")

        # --- SCALING & NORMALIZATION ---
        st.subheader("⚖️ Scaling & Normalization")
        if numeric_cols:
            scale_col = st.selectbox("Select Column to Scale:", numeric_cols, key="scale_box")
            scale_method = st.radio("Choose Method:", ["Min-Max Scaling (0 to 1)", "Z-Score (Standardization)"])
            
            if st.button("Apply Scaling"):
                if scale_method == "Min-Max Scaling (0 to 1)":
                    c_min = df[scale_col].min()
                    c_max = df[scale_col].max()
                    st.session_state.df[scale_col] = (df[scale_col] - c_min) / (c_max - c_min)
                    st.session_state.history.append(f"Min-Max Scaled {scale_col}")
                    st.success(f"✅ Success! {scale_col} now ranges from 0 to 1.")
                elif scale_method == "Z-Score (Standardization)":
                    c_mean = df[scale_col].mean()
                    c_std = df[scale_col].std()
                    st.session_state.df[scale_col] = (df[scale_col] - c_mean) / c_std
                    st.session_state.history.append(f"Z-Score Standardized {scale_col}")
                    st.success(f"✅ Success! {scale_col} has mean=0 and std=1.")

        # --- CATEGORICAL TOOLS ---
        st.subheader("🔤 Categorical Tools")
        cat_cols = df.select_dtypes(include=['object']).columns.tolist()
        if cat_cols:
            cat_col = st.selectbox("Select Text Column to Clean:", cat_cols)
            if st.button("Lowercase & Trim"):
                st.session_state.df[cat_col] = st.session_state.df[cat_col].astype(str).str.lower().str.strip()
                st.session_state.history.append(f"Cleaned {cat_col}: Lowercase & Trimmed")
                st.success(f"✅ Successfully cleaned {cat_col}!")
        
        # --- DATA VALIDATION RULES ---
        st.subheader("🛡️ Data Validation Rules")
        valid_col = st.selectbox("Select Column to Validate:", df.columns, key="valid_box")
        
        if df[valid_col].dtype in ['float64', 'int64']:
            st.write(f"**Rule:** Range Check (Must be >= 0)")
            if st.button("Apply Range Restriction"):
                invalid_count = len(df[df[valid_col] < 0])
                st.session_state.df[valid_col] = df[valid_col].apply(lambda x: x if x >= 0 else 0)
                st.session_state.history.append(f"Validation: Restricted {valid_col} range to >= 0. Fixed {invalid_count} values.")
                st.success(f"✅ Range Check Complete!")

        # --- AI ASSISTANT ---
        st.divider()
        st.subheader("🤖 AI Assistant (Optional)")
        ai_toggle = st.checkbox("Enable AI Assistant")
        if ai_toggle:
            user_input = st.text_input("Describe what you want to do with your data:")
            if user_input:
                st.warning("⚠️ AI suggestions may not always be perfect")
                if "missing" in user_input.lower():
                    st.info("👉 Suggestion: Fill missing values using median for numeric columns.")
                elif "outlier" in user_input.lower():
                    st.info("👉 Suggestion: Use IQR method to remove or cap outliers.")
                else:
                    st.info("👉 Suggestion: Check for duplicates or scale your numeric columns.")

# --- PAGE C: VIZ (DYNAMIC BUILDER) ---
elif page == "Page C: Viz":
    st.title("📊 Visualization Studio")
    if st.session_state.df is not None:
        # We work on a copy to keep the original safe during filtering
        df = st.session_state.df.copy()
        
        # --- 1. DYNAMIC FILTERING (LO6) ---
        st.sidebar.header("🔍 Global Filters")
        
        # Automatically find Categorical columns (Text) for filtering
        cat_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()

        if cat_cols:
            filter_col = st.sidebar.selectbox("Select Filter Column:", cat_cols)
            unique_vals = df[filter_col].unique().tolist()
            selected_vals = st.sidebar.multiselect(f"Filter by {filter_col}:", unique_vals, default=unique_vals)
            
            # Apply Filter
            df = df[df[filter_col].isin(selected_vals)]
        
        # Aggregation Logic (Now works for ANY column)
        if st.sidebar.checkbox("Show Summary Statistics (Mean)"):
            if cat_cols:
                group_col = st.sidebar.selectbox("Group Statistics By:", cat_cols)
                st.write(f"### Aggregated Data (Mean) by {group_col}")
                st.dataframe(df.groupby(group_col).mean(numeric_only=True))
            else:
                st.write("### Dataset Mean")
                st.dataframe(df.mean(numeric_only=True))

        # --- 2. DYNAMIC CHART BUILDER ---
        st.subheader("Build Your Chart")
        chart_type = st.selectbox("Select Chart Type:", 
                                 ["Histogram", "Bar Chart (Aggregated)", "Scatter Plot", "Box Plot", "Line Chart", "Heatmap (Correlation)"])
        
        # --- 3. CHART LOGIC (UNIVERSAL) ---
        if chart_type == "Histogram":
            x_axis = st.selectbox("Select Numeric Column:", numeric_cols)
            fig = px.histogram(df, x=x_axis, title=f"Distribution of {x_axis}", nbins=30, template="plotly_white")
            st.plotly_chart(fig)

        elif chart_type == "Bar Chart (Aggregated)":
            # Group by a Category, Measure a Number
            x_axis = st.selectbox("Group By (Category):", cat_cols if cat_cols else df.columns)
            y_axis = st.selectbox("Measure (Numeric):", numeric_cols)
            
            # Aggregate to get the Mean
            bar_data = df.groupby(x_axis)[y_axis].mean().reset_index()
            fig = px.bar(bar_data, x=x_axis, y=y_axis, title=f"Average {y_axis} by {x_axis}", color=x_axis)
            st.plotly_chart(fig)

        elif chart_type == "Scatter Plot":
            x_axis = st.selectbox("X-Axis (Numeric):", numeric_cols)
            y_axis = st.selectbox("Y-Axis (Numeric):", numeric_cols)
            # Use the first categorical column for color if it exists
            color_col = st.selectbox("Color by:", [None] + cat_cols)
            fig = px.scatter(df, x=x_axis, y=y_axis, color=color_col, title=f"{x_axis} vs {y_axis}")
            st.plotly_chart(fig)

        elif chart_type == "Box Plot":
            y_axis = st.selectbox("Numeric Column:", numeric_cols)
            x_axis = st.selectbox("Group By (Optional):", [None] + cat_cols)
            fig = px.box(df, x=x_axis, y=y_axis, title=f"Outlier Analysis: {y_axis}")
            st.plotly_chart(fig)

        elif chart_type == "Line Chart":
            # For non-timeseries, it shows the trend across rows
            y_col = st.selectbox("Column to Trend:", numeric_cols)
            fig = px.line(df.sort_index(), y=y_col, title=f"Trend of {y_col} across dataset")
            st.plotly_chart(fig)

        elif chart_type == "Heatmap (Correlation)":
            if len(numeric_cols) >= 2:
                st.write("### Pearson Correlation Matrix")
                corr = df.corr(numeric_only=True)
                fig = px.imshow(corr, text_auto=True, aspect="auto", title="Feature Correlation Heatmap", color_continuous_scale='RdBu_r')
                st.plotly_chart(fig)
            else:
                st.warning("Not enough numeric columns for a heatmap.")

    else:
        st.warning("Please upload data first!")

# --- PAGE D: EXPORT (ADVANCED AUDIT) ---
elif page == "Page D: Export":
    st.title("📥 Export & Audit Report")
    
    if st.session_state.df is not None:
        from datetime import datetime
        
        # 1. Create the Audit Header
        st.subheader("Final Transformation Log")
        report_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Format the log for the report
        full_report = f"--- DATA TRANSFORMATION REPORT ---\n"
        full_report += f"Timestamp: {report_time}\n"
        full_report += f"Dataset: Titanic.csv\n"
        full_report += "----------------------------------\n"
        
        for step in st.session_state.history:
            full_report += f"- {step}\n"
        
        # Display it on screen
        st.text_area("Audit Trail (Metadata):", full_report, height=200)

        # 2. Advanced Export Logic
        st.subheader("Download Processed Data")
        
        # Convert DF to CSV
        csv_data = st.session_state.df.to_csv(index=False).encode('utf-8')
        
        # CREATE THE FILENAME WITH TIMESTAMP
        file_name = f"titanic_cleaned_{datetime.now().strftime('%H%M%S')}.csv"
        
        st.download_button(
            label="💾 Download CSV + Metadata",
            data=csv_data,
            file_name=file_name,
            mime='text/csv',
            help="Click to download the processed dataset with all changes applied."
        )
        
        st.info("💡 Tip: The filename includes a timestamp to ensure version control (LO8).")
    else:
        st.warning("No data found to export.")    
    