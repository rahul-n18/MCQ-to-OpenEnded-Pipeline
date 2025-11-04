"""
Configuration file for MCQ-to-OpenEnded Pipeline
Contains all constants and settings for reproducibility
"""

import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
CONVERTED_DATA_DIR = DATA_DIR / "converted"
VALIDATION_DATA_DIR = DATA_DIR / "validation"
LOGS_DIR = PROJECT_ROOT / "logs"

# Create directories if they don't exist
for directory in [DATA_DIR, RAW_DATA_DIR, CONVERTED_DATA_DIR, VALIDATION_DATA_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# OpenAI Configuration
OPENAI_MODEL = "gpt-4.1-mini"  # Better performance for validation (upgraded from nano)
OPENAI_TEMPERATURE = 0.7
OPENAI_MAX_TOKENS = 500

# Dataset Configuration
RANDOM_SEED = 42
MMLU_SAMPLES = 250
COMMONSENSE_SAMPLES = 250
TOTAL_SAMPLES = MMLU_SAMPLES + COMMONSENSE_SAMPLES

# Validation Configuration
VALIDATION_SAMPLE_SIZE = 50
VALIDATION_TEMPERATURE = 0.3  # Lower temperature for consistent validation

# Dataset names (HuggingFace)
MMLU_DATASET = "cais/mmlu"
MMLU_SUBSET = "high_school_biology"  # Science domain
COMMONSENSE_DATASET = "tau/commonsense_qa"

# Conversion prompt template
CONVERSION_PROMPT_TEMPLATE = """Convert the following multiple-choice question into an open-ended question.
The converted question should:
1. Preserve the original difficulty and intent
2. Remove all answer choices
3. Be answerable in a few words or a short phrase
4. Maintain the same domain and context
5. Include ALL necessary context from the original question
6. If the original question refers to specific statements or options, include them in the converted question

Original MCQ:
Question: {question}
Choices: {choices}

Provide ONLY the converted open-ended question, nothing else."""

# Answer generation prompt template
ANSWER_PROMPT_TEMPLATE = """Answer the following question concisely and accurately.
Provide your answer in this exact format:
Answer: [your answer here]

Question: {question}"""

# Answer validation prompt template
VALIDATION_PROMPT_TEMPLATE = """Evaluate if the generated answer is semantically correct compared to the ground truth.

Ground Truth: {ground_truth}
Generated Answer: {generated_answer}

Respond MATCH if ANY of these are true:
1. The answers mean the same thing (synonyms/paraphrases count: "moving"="traveling", "mountain"="mountain range")
2. Generated answer contains or mentions the ground truth concept (e.g., if ground truth is "bacteria", generated answer mentions "bacteria" anywhere)
3. Generated answer is more detailed but includes the core concept from ground truth
4. Generated answer is less specific but still factually correct (e.g., "mitochondria" for "mitochondrial matrix")
5. Minor wording differences but same factual content
6. Generated answer is a broader category that includes the ground truth (e.g., "social science" includes "history studies")
7. Generated answer demonstrates understanding of the same concept with different terminology
8. Generated answer provides the correct scientific/technical information even if phrased differently

Respond NOMATCH only if:
- Factually wrong or contradicts ground truth
- Completely different topic with no overlap
- Missing the key concept entirely
- The generated answer is about a different subject matter entirely

Be VERY LENIENT. If the generated answer demonstrates correct understanding of the concept, respond MATCH.

Respond with ONLY one word: MATCH or NOMATCH"""


# Logging configuration
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_LEVEL = "INFO"


def get_generation_temperature(question_text, question_type):
    """Adaptive temperature based on question complexity"""
    complexity_indicators = [
        "explain", "describe", "analyze", "compare", "evaluate", 
        "why", "how", "what factors", "relationship between"
    ]
    
    if any(indicator in question_text.lower() for indicator in complexity_indicators):
        return 0.7  # Higher for complex questions
    elif question_type == "science":
        return 0.5  # Medium for scientific questions
    else:
        return 0.6  # Default for commonsense

# Updated validation temperature
VALIDATION_TEMPERATURE = 0.15  # Slight flexibility instead of 0.0
