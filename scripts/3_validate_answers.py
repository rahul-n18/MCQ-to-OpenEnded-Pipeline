#Generates answers to converted questions and validates them against ground truth

import json
import logging
import os
import re
import random
import time
from datetime import datetime
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent))

from openai import OpenAI
from dotenv import load_dotenv
from tqdm import tqdm
import pandas as pd
import config

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=config.LOG_LEVEL,
    format=config.LOG_FORMAT,
    handlers=[
        logging.FileHandler(config.LOGS_DIR / f"3_validate_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def load_jsonl(filepath):
    """Load data from JSONL file"""
    data = []
    with open(filepath, 'r') as f:
        for line in f:
            data.append(json.loads(line.strip()))
    return data


def generate_answer(question):
    """
    Generate answer to open-ended question using OpenAI API

    Args:
        question: The question text

    Returns:
        Generated answer text
    """
    try:
        prompt = config.ANSWER_PROMPT_TEMPLATE.format(question=question)

        response = client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a knowledgeable assistant that answers questions accurately and concisely."},
                {"role": "user", "content": prompt}
            ],
            temperature=config.VALIDATION_TEMPERATURE,
            max_tokens=config.OPENAI_MAX_TOKENS
        )

        answer = response.choices[0].message.content.strip()
        tokens = response.usage.total_tokens

        return {
            "success": True,
            "answer": answer,
            "tokens": tokens,
            "error": None
        }

    except Exception as e:
        logger.error(f"Error generating answer: {e}")
        return {
            "success": False,
            "answer": None,
            "tokens": 0,
            "error": str(e)
        }




# def extract_answer(answer_text):
    """
    Extract core answer from formatted response using regex

    Args:
        answer_text: Full answer text from LLM

    Returns:
        Extracted answer string
    """
    # Pattern 1: "Answer: X"
    pattern1 = r"Answer:\s*(.+?)(?:\n|$)"
    match = re.search(pattern1, answer_text, re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Pattern 2: "The answer is X"
    pattern2 = r"(?:the answer is|it is)\s+(.+?)(?:\.|$)"
    match = re.search(pattern2, answer_text, re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Pattern 3: Just return first sentence if no pattern found
    sentences = answer_text.split('.')
    if sentences:
        return sentences[0].strip()

    return answer_text.strip()


    import re
    
    # Comprehensive regex patterns for different answer formats
    patterns = [
        # Direct answer patterns
        r"(?:Answer|answer):\s*(.+?)(?:\n|$)",
        r"(?:The answer is|the answer is)\s+(.+?)(?:\.|$)",
        
        # Conclusion patterns  
        r"(?:In conclusion|Therefore|Thus|Hence),?\s*(.+?)(?:\.|$)",
        r"(?:The correct answer is|correct answer is)\s+(.+?)(?:\.|$)",
        
        # Scientific/technical patterns
        r"(?:The result is|result is)\s+(.+?)(?:\.|$)",
        r"(?:This is|It is)\s+(.+?)(?:\.|$)",
        r"(?:The solution is|solution is)\s+(.+?)(?:\.|$)",
        
        # Simple patterns for direct answers
        r"^([A-Z][a-zA-Z\s]{1,50})(?:\.|$)",  # Capitalized words
        r"(\d+(?:\.\d+)?%?)",  # Numbers with percentages
    ]
    
    # Try each pattern
    for pattern in patterns:
        match = re.search(pattern, answer_text, re.IGNORECASE | re.MULTILINE)
        if match:
            extracted = match.group(1).strip()
            if len(extracted) > 2 and len(extracted) < 100:
                return extracted
    
    # Fallback: Use LLM extraction instead of first sentence
    #return extract_answer_with_llm(answer_text)

def extract_answer(answer_text):
    """
    Simplified answer extraction with clear fallback strategies
    
    Args:
        answer_text: Full answer text from LLM
        
    Returns:
        Extracted answer string (non-null)
    """
    if not answer_text or not isinstance(answer_text, str):
        return ""
    
    answer_text = answer_text.strip()
    
    # Strategy 1: Look for explicit "Answer:" markers
    answer_pattern = r"(?:^|\n)Answer:\s*(.+?)(?:\n|$)"
    match = re.search(answer_pattern, answer_text, re.IGNORECASE | re.MULTILINE)
    if match:
        extracted = match.group(1).strip()
        if len(extracted) > 3:  # Must be substantial
            logger.debug(f"Extracted via Answer: marker: {extracted[:50]}...")
            return extracted
    
    # Strategy 2: If text is concise and direct, use it as-is
    if len(answer_text) < 150 and not answer_text.lower().startswith(('explanation:', 'let me explain', 'i cannot')):
        logger.debug(f"Using full text (concise): {answer_text[:50]}...")
        return answer_text
    
    # Strategy 3: Extract the last sentence (often the conclusion)
    sentences = re.split(r'(?<=[.!?])\s+', answer_text)
    sentences = [s.strip() for s in sentences if s.strip() and len(s) > 10]
    
    if sentences:
        # Use the last substantial sentence
        extracted = sentences[-1]
        logger.debug(f"Extracted via last sentence: {extracted[:50]}...")
        return extracted
    
    # Fallback: return original text
    logger.warning(f"Could not extract answer, returning full text: {answer_text[:50]}...")
    return answer_text

def validate_answer(generated_answer, ground_truth):
    """
    Validate generated answer against ground truth using GPT

    Args:
        generated_answer: The extracted answer from LLM
        ground_truth: The correct answer

    Returns:
        Dictionary with validation result
    """
    try:
        prompt = config.VALIDATION_PROMPT_TEMPLATE.format(
            ground_truth=ground_truth,
            generated_answer=generated_answer
        )

        response = client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are an expert evaluator that compares answers for semantic equivalence."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.0,  # Deterministic for validation
            max_tokens=10
        )

        result = response.choices[0].message.content.strip().upper()
        is_match = result == "MATCH"

        return {
            "success": True,
            "is_match": is_match,
            "validation_response": result,
            "tokens": response.usage.total_tokens,
            "error": None
        }

    except Exception as e:
        logger.error(f"Error validating answer: {e}")
        return {
            "success": False,
            "is_match": False,
            "validation_response": None,
            "tokens": 0,
            "error": str(e)
        }


def process_validation(input_file, output_file):
    """
    Process all converted questions and validate answers

    Args:
        input_file: Path to converted questions JSONL
        output_file: Path to save validation results

    Returns:
        Dictionary with statistics
    """
    logger.info(f"Loading converted questions from {input_file}...")
    questions = load_jsonl(input_file)
    logger.info(f"Loaded {len(questions)} questions")

    validation_results = []
    total_tokens = 0
    successful_validations = 0
    matched_answers = 0

    logger.info("Starting answer generation and validation...")

    for question_data in tqdm(questions, desc="Validating answers"):
        # Skip if conversion failed
        if not question_data.get("conversion_success", False):
            logger.warning(f"Skipping {question_data['id']} - conversion failed")
            continue

        # Generate answer
        answer_result = generate_answer(question_data["converted_question"])

        if not answer_result["success"]:
            logger.warning(f"Failed to generate answer for {question_data['id']}")
            validation_results.append({
                **question_data,
                "generated_answer_full": None,
                "generated_answer_extracted": None,
                "validation_success": False,
                "is_match": False,
                "validation_error": answer_result["error"]
            })
            continue

        # Extract answer
        extracted_answer = extract_answer(answer_result["answer"])
        total_tokens += answer_result["tokens"]

        # Validate against ground truth
        validation_result = validate_answer(
            extracted_answer,
            question_data["correct_answer_text"]
        )
        total_tokens += validation_result["tokens"]

        # Create output record
        result_record = {
            **question_data,
            "generated_answer_full": answer_result["answer"],
            "generated_answer_extracted": extracted_answer,
            "validation_success": validation_result["success"],
            "is_match": validation_result["is_match"],
            "validation_response": validation_result["validation_response"],
            "validation_error": validation_result["error"],
            "tokens_used_validation": answer_result["tokens"] + validation_result["tokens"],
            "validation_timestamp": datetime.now().isoformat()
        }

        validation_results.append(result_record)

        # Update statistics
        if validation_result["success"]:
            successful_validations += 1
            if validation_result["is_match"]:
                matched_answers += 1

        # Small delay to avoid rate limits
        time.sleep(0.1)

    # Save validation results
    logger.info(f"Saving validation results to {output_file}...")
    with open(output_file, 'w') as f:
        for record in validation_results:
            f.write(json.dumps(record) + '\n')

    # Calculate statistics
    accuracy = (matched_answers / successful_validations * 100) if successful_validations > 0 else 0
    estimated_cost = (total_tokens * 0.0015 / 1000)  # Approximate

    stats = {
        "total_questions": len(questions),
        "validated_questions": successful_validations,
        "matched_answers": matched_answers,
        "accuracy_percentage": round(accuracy, 2),
        "total_tokens": total_tokens,
        "estimated_cost_usd": round(estimated_cost, 4)
    }

    return stats, validation_results


def generate_manual_review_samples(validation_results, sample_size=50, seed=42):
    """
    Generate random samples for manual review

    Args:
        validation_results: List of validation result dictionaries
        sample_size: Number of samples to extract
        seed: Random seed for reproducibility

    Returns:
        DataFrame with samples for manual review
    """
    random.seed(seed)

    # Filter successful validations
    valid_results = [r for r in validation_results if r.get("validation_success", False)]

    if len(valid_results) < sample_size:
        logger.warning(f"Only {len(valid_results)} valid results available, sampling all")
        samples = valid_results
    else:
        samples = random.sample(valid_results, sample_size)

    # Create DataFrame for easy review
    review_data = []
    for sample in samples:
        review_data.append({
            "id": sample["id"],
            "source": sample["source"],
            "original_question": sample["original_question"],
            "converted_question": sample["converted_question"],
            "ground_truth": sample["correct_answer_text"],
            "generated_answer": sample["generated_answer_extracted"],
            "auto_validation": "MATCH" if sample["is_match"] else "NOMATCH",
            "manual_validation": ""  # Empty column for manual review
        })

    df = pd.DataFrame(review_data)
    return df


def main():
    """Main execution function"""
    logger.info("="*50)
    logger.info("Starting Answer Validation Process")
    logger.info(f"Model: {config.OPENAI_MODEL}")
    logger.info(f"Validation Temperature: {config.VALIDATION_TEMPERATURE}")
    logger.info("="*50)

    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        logger.error("OPENAI_API_KEY not found in environment variables!")
        return

    try:
        # Process validation
        input_file = config.CONVERTED_DATA_DIR / "converted_questions.jsonl"
        output_file = config.VALIDATION_DATA_DIR / "validation_results.jsonl"

        if not input_file.exists():
            logger.error(f"Input file not found: {input_file}")
            logger.error("Please run 2_convert_questions.py first")
            return

        stats, validation_results = process_validation(input_file, output_file)

        # Generate manual review samples
        logger.info(f"\nGenerating {config.VALIDATION_SAMPLE_SIZE} samples for manual review...")
        review_df = generate_manual_review_samples(
            validation_results,
            sample_size=config.VALIDATION_SAMPLE_SIZE,
            seed=config.RANDOM_SEED
        )

        review_file = config.VALIDATION_DATA_DIR / "manual_review_samples.csv"
        review_df.to_csv(review_file, index=False)
        logger.info(f"Manual review samples saved to: {review_file}")

        # Print summary
        logger.info("="*50)
        logger.info("Validation Complete!")
        logger.info(f"Total Questions: {stats['total_questions']}")
        logger.info(f"Successfully Validated: {stats['validated_questions']}")
        logger.info(f"Matched Answers: {stats['matched_answers']}")
        logger.info(f"Accuracy: {stats['accuracy_percentage']:.2f}%")
        logger.info(f"Total Tokens Used: {stats['total_tokens']:,}")
        logger.info(f"Estimated Cost: ${stats['estimated_cost_usd']:.4f}")
        logger.info(f"Output saved to: {output_file}")
        logger.info("="*50)

        # Save stats
        stats_file = config.VALIDATION_DATA_DIR / "validation_stats.json"
        with open(stats_file, 'w') as f:
            json.dump(stats, f, indent=2)
        logger.info(f"Statistics saved to: {stats_file}")

    except Exception as e:
        logger.error(f"Fatal error in main execution: {e}")
        raise


if __name__ == "__main__":
    main()
