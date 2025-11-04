#!/bin/bash

# MCQ-to-OpenEnded Pipeline Runner
# Runs all 4 scripts sequentially

echo "========================================"
echo "  MCQ-to-OpenEnded Pipeline Runner"
echo "========================================"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found"
    echo "Please create a .env file with your OPENAI_API_KEY"
    exit 1
fi

# Step 1: Download Data
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Step 1/4: Downloading Data..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python3 scripts/1_download_data.py
if [ $? -ne 0 ]; then
    echo "❌ Step 1 failed! Stopping pipeline."
    exit 1
fi
echo "✓ Step 1 complete!"
echo ""

# Step 2: Convert Questions
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Step 2/4: Converting Questions..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python3 scripts/2_convert_questions.py
if [ $? -ne 0 ]; then
    echo "❌ Step 2 failed! Stopping pipeline."
    exit 1
fi
echo "✓ Step 2 complete!"
echo ""

# Step 3: Validate Answers
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Step 3/4: Validating Answers..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python3 scripts/3_validate_answers.py
if [ $? -ne 0 ]; then
    echo "❌ Step 3 failed! Stopping pipeline."
    exit 1
fi
echo "✓ Step 3 complete!"
echo ""

# Step 4: Analyze Results
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Step 4/4: Analyzing Results..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python3 scripts/4_analyze_results.py
if [ $? -ne 0 ]; then
    echo "❌ Step 4 failed! Stopping pipeline."
    exit 1
fi
echo "✓ Step 4 complete!"
echo ""

# Success message
echo "========================================"
echo "✓ Pipeline completed successfully!"
echo "========================================"
echo ""
echo "📁 Results saved in:"
echo "  • data/raw/ - Downloaded data"
echo "  • data/converted/ - Converted questions"
echo "  • data/validation/ - Validation results"
echo "  • logs/ - Execution logs"
echo ""
