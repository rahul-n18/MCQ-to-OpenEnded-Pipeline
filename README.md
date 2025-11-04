# 🎯 MCQ-to-OpenEnded Pipeline

> **An automated data processing and evaluation pipeline** that converts multiple-choice questions (MCQs) from MMLU-Science and CommonsenseQA datasets into open-ended questions, then evaluates LLM performance on answering them.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--3.5--turbo-green.svg)](https://openai.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red.svg)](https://streamlit.io/)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [Installation](#-installation)
- [Usage](#-usage)
- [Configuration](#-configuration)
- [Pipeline Flow](#-pipeline-flow)
- [Dashboard](#-dashboard)
- [Cost Estimation](#-cost-estimation)
- [Reproducibility](#-reproducibility)
- [Troubleshooting](#-troubleshooting)
- [Extending the Pipeline](#-extending-the-pipeline)
- [Support](#-support)

---

## 🎨 Overview

This pipeline implements a complete data transformation and benchmarking system with three core phases:

| Phase | Description | Output |
|-------|-------------|--------|
| **1. Data Conversion** | Transforms 500 MCQs (250 from each dataset) into open-ended questions using GPT-3.5-turbo | Converted questions with metadata |
| **2. Answer Validation** | Generates answers and validates them against ground truth using regex extraction and GPT comparison | Validation results with accuracy metrics |
| **3. Analysis & Visualization** | Provides comprehensive logging, metrics, and visualization for research credibility | Interactive dashboard and analysis reports |

---

## ✨ Features

- 🔄 **Automated Conversion**: Seamlessly transforms MCQs to open-ended format while preserving intent
- 📊 **Comprehensive Validation**: Multi-layered validation with regex and semantic matching
- 📈 **Interactive Dashboard**: Beautiful Streamlit dashboard for exploring results
- 🔍 **Reproducibility**: Fixed random seeds, detailed logging, and version tracking
- 💰 **Cost-Effective**: Optimized for GPT-3.5-turbo (~$0.35 total cost)
- 📝 **Detailed Logging**: Timestamped logs for every pipeline stage
- 🎯 **Manual Review**: Exports samples for human validation

---

## 📁 Project Structure

```
MCQ-to-OpenEnded Pipeline/
├── 📄 README.md                    # This file
├── ⚙️  config.py                    # Configuration and constants
├── 📦 requirements.txt              # Python dependencies
├── 🚀 run_pipeline.sh               # Pipeline runner script
│
├── 📂 data/                         # Generated data (not in git)
│   ├── 📂 raw/                      # Original MCQ datasets
│   │   ├── mmlu_science_raw.jsonl
│   │   ├── commonsense_qa_raw.jsonl
│   │   └── combined_raw.jsonl
│   ├── 📂 converted/                # Transformed questions
│   │   ├── converted_questions.jsonl
│   │   └── conversion_stats.json
│   └── 📂 validation/               # Validation results & analysis
│       ├── validation_results.jsonl
│       ├── validation_stats.json
│       ├── analysis_summary.json
│       ├── manual_review_samples.csv
│       ├── accuracy_by_domain.png
│       └── conversion_success_rate.png
│
├── 📂 logs/                         # Execution logs (not in git)
│   ├── 1_download_*.log
│   ├── 2_convert_*.log
│   ├── 3_validate_*.log
│   └── 4_analyze_*.log
│
├── 📂 scripts/                      # Core pipeline scripts
│   ├── 1_download_data.py           # Download datasets from HuggingFace
│   ├── 2_convert_questions.py       # Convert MCQs to open-ended
│   ├── 3_validate_answers.py        # Generate & validate answers
│   └── 4_analyze_results.py         # Generate analysis & metrics
│
└── 🎨 streamlit_app.py              # Interactive dashboard
```

---

## 🚀 Quick Start

### Prerequisites

- **Python** 3.8 or higher
- **OpenAI API Key** ([Get one here](https://platform.openai.com/api-keys))

### Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd MP-Project
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your OpenAI API key:**
   ```bash
   # Create .env file
   echo "OPENAI_API_KEY=your_api_key_here" > .env
   ```

---

## 💻 Usage

### Running the Complete Pipeline

Execute all scripts in sequence using the provided script:

```bash
bash run_pipeline.sh
```

Or run individually:

```bash
# Step 1: Download datasets (MMLU-Science + CommonsenseQA)
python scripts/1_download_data.py

# Step 2: Convert MCQs to open-ended questions
python scripts/2_convert_questions.py

# Step 3: Generate answers and validate against ground truth
python scripts/3_validate_answers.py

# Step 4: Analyze results and generate reports
python scripts/4_analyze_results.py

# Step 5: Launch interactive dashboard
streamlit run streamlit_app.py
```

---

## 📝 Individual Script Details

### 1️⃣ Download Data

**Script:** `scripts/1_download_data.py`

Downloads 250 questions from MMLU-Science (Biology subset) and 250 questions from CommonsenseQA.

**Features:**
- ✅ Fixed random seed (42) for reproducibility
- ✅ Saves as JSONL format
- ✅ Combines datasets into single file

**Output Files:**
- `data/raw/mmlu_science_raw.jsonl`
- `data/raw/commonsense_qa_raw.jsonl`
- `data/raw/combined_raw.jsonl`

---

### 2️⃣ Convert Questions

**Script:** `scripts/2_convert_questions.py`

Converts each MCQ to an open-ended format using OpenAI API.

**Features:**
- ✅ Preserves question difficulty and intent
- ✅ Tracks token usage and costs
- ✅ Handles API errors gracefully
- ✅ Progress tracking with tqdm

**Output Files:**
- `data/converted/converted_questions.jsonl`
- `data/converted/conversion_stats.json`

**Estimated Cost:** ~$0.15

---

### 3️⃣ Validate Answers

**Script:** `scripts/3_validate_answers.py`

Generates answers to converted questions and validates them against ground truth.

**Features:**
- ✅ Dual validation: regex extraction + semantic matching
- ✅ Exports samples for manual review
- ✅ Comprehensive validation statistics

**Output Files:**
- `data/validation/validation_results.jsonl`
- `data/validation/validation_stats.json`
- `data/validation/manual_review_samples.csv`

**Estimated Cost:** ~$0.19

---

### 4️⃣ Analyze Results

**Script:** `scripts/4_analyze_results.py`

Analyzes validation results and generates comprehensive reports.

**Features:**
- ✅ Domain-specific accuracy analysis
- ✅ Visualizations (charts, graphs)
- ✅ Reproducibility report
- ✅ Statistical summaries

**Output Files:**
- `data/validation/analysis_summary.json`
- `data/validation/accuracy_by_domain.png`
- `data/validation/conversion_success_rate.png`

---

## 🎛️ Configuration

All settings are centralized in [`config.py`](config.py):

```python
# Model Configuration
OPENAI_MODEL = "gpt-4.1-mini"
OPENAI_TEMPERATURE = 0.7
OPENAI_MAX_TOKENS = 500

# Dataset Configuration
RANDOM_SEED = 42
MMLU_SAMPLES = 250
COMMONSENSE_SAMPLES = 250

# Validation Configuration
VALIDATION_SAMPLE_SIZE = 50
VALIDATION_TEMPERATURE = 0.15
```

Modify these values to customize the pipeline behavior.

---

## 🔄 Pipeline Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    Raw MCQ Data                              │
│         (MMLU-Science + CommonsenseQA)                      │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│          1_download_data.py                                  │
│  Downloads 500 questions (250 from each dataset)            │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│         data/raw/*.jsonl                                     │
│  Original MCQ datasets in JSONL format                      │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│        2_convert_questions.py + OpenAI API                   │
│  Converts MCQs to open-ended format                         │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│    data/converted/converted_questions.jsonl                 │
│  Transformed questions with metadata                        │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│        3_validate_answers.py + OpenAI API                   │
│  Generates answers and validates against ground truth       │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│    data/validation/validation_results.jsonl                 │
│  Validation results with accuracy metrics                   │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│        4_analyze_results.py                                  │
│  Generates analysis reports and visualizations              │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              streamlit_app.py                                │
│         Interactive Dashboard                                │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎨 Dashboard

Launch the interactive Streamlit dashboard:

```bash
streamlit run streamlit_app.py
```

Access at: **`http://localhost:8501`**

### Dashboard Features

| Tab | Description |
|-----|-------------|
| **📊 Overview** | Pipeline statistics and domain comparison |
| **📈 Accuracy Analysis** | Interactive charts and metrics |
| **🔍 Sample Browser** | View individual question transformations |
| **✏️ Manual Review** | 50 samples for external validation |
| **🔬 Reproducibility** | Configuration, environment, and cost details |

---

## 💰 Cost Estimation

Based on GPT-3.5-turbo pricing ($0.0015/1K input tokens, $0.002/1K output tokens):

| Phase | Estimated Cost |
|-------|---------------|
| Question Conversion | ~$0.15 |
| Answer Validation | ~$0.19 |
| **Total MVP Cost** | **~$0.35** |

> ⚠️ **Note:** Actual costs may vary based on question complexity and response length.

---

## 🔬 Reproducibility

The pipeline ensures reproducibility through:

- ✅ **Fixed Random Seeds**: All sampling uses `RANDOM_SEED = 42`
- ✅ **Detailed Logging**: Timestamped logs in `logs/` directory
- ✅ **Version Tracking**: Model versions, parameters, and configurations saved
- ✅ **Comprehensive Reports**: Full environment and execution details in outputs

### Log Files

All scripts generate detailed logs in the `logs/` directory:

```
logs/
├── 1_download_YYYYMMDD_HHMMSS.log
├── 2_convert_YYYYMMDD_HHMMSS.log
├── 3_validate_YYYYMMDD_HHMMSS.log
└── 4_analyze_YYYYMMDD_HHMMSS.log
```

---

## 🔍 Manual Review

After running the validation script, review samples in:

```
data/validation/manual_review_samples.csv
```

The CSV contains:
- ✅ Original MCQ question
- ✅ Converted open-ended question
- ✅ Ground truth answer
- ✅ Generated answer
- ✅ Automatic validation result
- ✅ Empty column for manual validation

This allows you to calculate the agreement rate between automatic validation and human judgment (target: **85% agreement**).

---

## 🛠️ Troubleshooting

### ❌ "OPENAI_API_KEY not found"

**Solution:**
- Ensure you've created a `.env` file
- Verify the key is valid and has sufficient credits
- Check that the key is properly formatted: `OPENAI_API_KEY=your_key_here`

---

### ❌ "Input file not found"

**Solution:**
- Scripts must be run in sequence (1 → 2 → 3 → 4)
- Check that previous scripts completed successfully
- Verify files exist in `data/` subdirectories

---

### ❌ "Rate limit exceeded"

**Solution:**
- The scripts include small delays (0.1s) between API calls
- For large datasets, consider increasing delays in the script
- Monitor your OpenAI usage dashboard

---

### ❌ "Dashboard shows no data"

**Solution:**
- Ensure you've run all 4 scripts successfully
- Check that `data/validation/validation_results.jsonl` exists
- Refresh the dashboard after running scripts

---

## 🔧 Extending the Pipeline

### Add More Datasets

Edit [`config.py`](config.py) to include additional HuggingFace datasets:

```python
NEW_DATASET = "dataset_name"
NEW_SAMPLES = 250
```

---

### Change Models

Update the model in [`config.py`](config.py):

```python
OPENAI_MODEL = "gpt-4"  # Or any other OpenAI model
```

---

### Modify Prompts

Customize conversion/validation prompts in [`config.py`](config.py):

```python
CONVERSION_PROMPT_TEMPLATE = """Your custom prompt here..."""
```

---

### Adjust Sample Sizes

Change the number of questions or validation samples:

```python
MMLU_SAMPLES = 500
VALIDATION_SAMPLE_SIZE = 100
```

---

## 📚 Support

For issues or questions:

1. 📖 Check the logs in `logs/` directory
2. ⚙️ Review the configuration in `config.py`
3. 📦 Ensure all dependencies are installed
4. 🔑 Verify your OpenAI API key is valid

---

## 📄 License

This project is provided as-is for educational and research purposes.

---

## 📝 Citation

If you use this pipeline in your research, please cite:

```
MCQ-to-OpenEnded Pipeline
An automated evaluation framework for LLM performance on transformed question formats
```

---

<div align="center">

**Built with ❤️ using Python, OpenAI API, HuggingFace Datasets, and Streamlit**

[⬆ Back to Top](#-mcq-to-openended-pipeline)

</div>
