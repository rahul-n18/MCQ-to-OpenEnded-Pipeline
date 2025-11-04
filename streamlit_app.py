"""
Streamlit Dashboard for MCQ-to-OpenEnded Pipeline
Visualizes results and provides interactive exploration
"""

import streamlit as st
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import config

# Page configuration
st.set_page_config(
    page_title="MCQ Pipeline Dashboard",
    page_icon="📊",
    layout="wide"
)


@st.cache_data
def load_jsonl(filepath):
    """Load data from JSONL file"""
    data = []
    if not Path(filepath).exists():
        return data
    with open(filepath, 'r') as f:
        for line in f:
            data.append(json.loads(line.strip()))
    return data


@st.cache_data
def load_json(filepath):
    """Load data from JSON file"""
    if not Path(filepath).exists():
        return {}
    with open(filepath, 'r') as f:
        return json.load(f)


def main():
    st.title("📊 MCQ-to-OpenEnded Pipeline Dashboard")
    st.markdown("---")

    # Check if data exists
    validation_file = config.VALIDATION_DATA_DIR / "validation_results.jsonl"
    summary_file = config.VALIDATION_DATA_DIR / "analysis_summary.json"

    if not validation_file.exists():
        st.warning("⚠️ No validation results found. Please run the pipeline scripts first.")
        st.markdown("""
        ### Getting Started
        1. Run `python scripts/1_download_data.py` to download datasets
        2. Run `python scripts/2_convert_questions.py` to convert MCQs
        3. Run `python scripts/3_validate_answers.py` to validate answers
        4. Run `python scripts/4_analyze_results.py` to generate analysis
        5. Refresh this dashboard
        """)
        return

    # Load data
    validation_results = load_jsonl(validation_file)
    summary = load_json(summary_file)

    # Sidebar - Filters
    st.sidebar.header("Filters")

    # Domain filter
    all_sources = list(set(r["source"] for r in validation_results))
    selected_sources = st.sidebar.multiselect(
        "Select Domains",
        all_sources,
        default=all_sources
    )

    # Filter data
    filtered_results = [r for r in validation_results if r["source"] in selected_sources]

    # Main content tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Overview",
        "🎯 Accuracy Analysis",
        "📝 Sample Browser",
        "🔍 Manual Review",
        "♻️ Reproducibility"
    ])

    # TAB 1: Overview
    with tab1:
        st.header("Pipeline Overview")

        if summary:
            overall = summary.get("overall_statistics", {})

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric(
                    "Total Questions",
                    overall.get("total_questions", 0)
                )

            with col2:
                st.metric(
                    "Successfully Validated",
                    overall.get("total_validated", 0)
                )

            with col3:
                st.metric(
                    "Matched Answers",
                    overall.get("total_matched", 0)
                )

            with col4:
                st.metric(
                    "Overall Accuracy",
                    f"{overall.get('overall_accuracy', 0):.2f}%"
                )

            st.markdown("---")

            # Domain comparison
            st.subheader("Domain Comparison")

            if "domain_statistics" in summary:
                domain_stats = summary["domain_statistics"]

                # Create comparison DataFrame
                comparison_data = []
                for domain, stats in domain_stats.items():
                    comparison_data.append({
                        "Domain": domain.replace("_", " ").title(),
                        "Total": stats["total_questions"],
                        "Converted": stats["conversion_success"],
                        "Validated": stats["validated"],
                        "Matched": stats["matched"],
                        "Accuracy (%)": stats["accuracy"]
                    })

                df_comparison = pd.DataFrame(comparison_data)
                st.dataframe(df_comparison, use_container_width=True)

    # TAB 2: Accuracy Analysis
    with tab2:
        st.header("Accuracy Analysis")

        if summary and "domain_statistics" in summary:
            domain_stats = summary["domain_statistics"]

            # Accuracy by domain bar chart
            fig_accuracy = go.Figure()

            domains = [d.replace("_", " ").title() for d in domain_stats.keys()]
            accuracies = [domain_stats[d]["accuracy"] for d in domain_stats.keys()]

            fig_accuracy.add_trace(go.Bar(
                x=domains,
                y=accuracies,
                text=[f"{a:.1f}%" for a in accuracies],
                textposition='outside',
                marker_color=['#3498db', '#e74c3c']
            ))

            fig_accuracy.update_layout(
                title="Answer Validation Accuracy by Domain",
                xaxis_title="Domain",
                yaxis_title="Accuracy (%)",
                yaxis_range=[0, 100],
                height=400
            )

            st.plotly_chart(fig_accuracy, use_container_width=True)

            # Conversion success rate
            st.subheader("Conversion Success Rate")

            conversion_rates = [
                domain_stats[d]["conversion_success"] / domain_stats[d]["total_questions"] * 100
                for d in domain_stats.keys()
            ]

            fig_conversion = go.Figure()

            fig_conversion.add_trace(go.Bar(
                x=domains,
                y=conversion_rates,
                text=[f"{r:.1f}%" for r in conversion_rates],
                textposition='outside',
                marker_color=['#2ecc71', '#f39c12']
            ))

            fig_conversion.update_layout(
                title="MCQ to Open-Ended Conversion Success Rate",
                xaxis_title="Domain",
                yaxis_title="Success Rate (%)",
                yaxis_range=[0, 100],
                height=400
            )

            st.plotly_chart(fig_conversion, use_container_width=True)

            # Match vs No Match distribution
            st.subheader("Answer Match Distribution")

            matched_count = sum(1 for r in filtered_results if r.get("is_match", False))
            not_matched_count = len(filtered_results) - matched_count

            fig_pie = go.Figure(data=[go.Pie(
                labels=['Matched', 'Not Matched'],
                values=[matched_count, not_matched_count],
                hole=0.3,
                marker_colors=['#2ecc71', '#e74c3c']
            )])

            fig_pie.update_layout(
                title="Answer Validation Results",
                height=400
            )

            st.plotly_chart(fig_pie, use_container_width=True)

    # TAB 3: Sample Browser
    with tab3:
        st.header("Sample Question Browser")

        if filtered_results:
            # Sample selection
            sample_idx = st.selectbox(
                "Select a question to view",
                range(len(filtered_results)),
                format_func=lambda x: f"{filtered_results[x]['id']} - {filtered_results[x]['source']}"
            )

            sample = filtered_results[sample_idx]

            # Display question details
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Original MCQ")
                st.write(f"**Question:** {sample['original_question']}")
                st.write("**Choices:**")
                for i, choice in enumerate(sample['original_choices']):
                    if i == sample['correct_answer_index']:
                        st.write(f"✅ {chr(65+i)}) {choice}")
                    else:
                        st.write(f"   {chr(65+i)}) {choice}")

            with col2:
                st.subheader("Converted Open-Ended")
                st.write(f"**Question:** {sample['converted_question']}")
                st.write(f"**Ground Truth:** {sample['correct_answer_text']}")

            st.markdown("---")

            # Validation results
            st.subheader("Validation Results")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.write(f"**Generated Answer (Full):**")
                st.info(sample.get('generated_answer_full', 'N/A'))

            with col2:
                st.write(f"**Extracted Answer:**")
                st.info(sample.get('generated_answer_extracted', 'N/A'))

            with col3:
                match_status = sample.get('is_match', False)
                st.write(f"**Validation Result:**")
                if match_status:
                    st.success("✅ MATCH")
                else:
                    st.error("❌ NO MATCH")

        else:
            st.info("No results to display. Adjust filters in the sidebar.")

    # TAB 4: Manual Review
    with tab4:
        st.header("Manual Review Samples")

        review_file = config.VALIDATION_DATA_DIR / "manual_review_samples.csv"

        if review_file.exists():
            df_review = pd.read_csv(review_file)

            st.info(f"📋 {len(df_review)} samples randomly selected for manual review")

            # Add search functionality
            search_term = st.text_input("Search questions:", "")

            if search_term:
                mask = df_review.apply(
                    lambda row: search_term.lower() in str(row).lower(),
                    axis=1
                )
                df_filtered = df_review[mask]
            else:
                df_filtered = df_review

            # Display with formatting
            st.dataframe(
                df_filtered,
                use_container_width=True,
                height=600
            )

            # Download button
            csv = df_review.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Manual Review CSV",
                data=csv,
                file_name="manual_review_samples.csv",
                mime="text/csv"
            )

        else:
            st.warning("Manual review samples not found. Please run `3_validate_answers.py`")

    # TAB 5: Reproducibility
    with tab5:
        st.header("Reproducibility Information")

        if summary and "reproducibility" in summary:
            repro = summary["reproducibility"]

            # Configuration
            st.subheader("Configuration")
            config_df = pd.DataFrame([
                {"Parameter": k, "Value": v}
                for k, v in repro["configuration"].items()
            ])
            st.table(config_df)

            # Environment
            st.subheader("Environment")
            env_info = repro["environment"]
            st.code(f"""
Python Version: {env_info['python_version']}
Platform: {env_info['platform']}
Architecture: {env_info['architecture']}
            """)

            # Datasets
            st.subheader("Datasets")
            dataset_info = repro["datasets"]
            st.code(f"""
MMLU Dataset: {dataset_info['mmlu']}
MMLU Subset: {dataset_info['mmlu_subset']}
CommonsenseQA Dataset: {dataset_info['commonsense']}
            """)

            # Costs
            st.subheader("Estimated Costs")

            conversion_stats_file = config.CONVERTED_DATA_DIR / "conversion_stats.json"
            validation_stats_file = config.VALIDATION_DATA_DIR / "validation_stats.json"

            total_cost = 0.0
            cost_data = []

            if conversion_stats_file.exists():
                conversion_stats = load_json(conversion_stats_file)
                conv_cost = conversion_stats.get("estimated_cost_usd", 0)
                total_cost += conv_cost
                cost_data.append({"Phase": "Conversion", "Cost (USD)": f"${conv_cost:.4f}"})

            if validation_stats_file.exists():
                validation_stats = load_json(validation_stats_file)
                val_cost = validation_stats.get("estimated_cost_usd", 0)
                total_cost += val_cost
                cost_data.append({"Phase": "Validation", "Cost (USD)": f"${val_cost:.4f}"})

            cost_data.append({"Phase": "TOTAL", "Cost (USD)": f"${total_cost:.4f}"})

            st.table(pd.DataFrame(cost_data))

        else:
            st.warning("Reproducibility information not found. Please run `4_analyze_results.py`")


if __name__ == "__main__":
    main()
