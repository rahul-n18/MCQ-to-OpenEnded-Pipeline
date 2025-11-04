#Convert MCQ questions to open-ended format 

import json
import logging
import os
import time
from datetime import datetime
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from openai import OpenAI, RateLimitError, APIError
from dotenv import load_dotenv
from tqdm import tqdm
import config
from tenacity import (
    retry,
    stop_after_attempt,
    wait_random_exponential,
    retry_if_exception_type
)

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=config.LOG_LEVEL,
    format=config.LOG_FORMAT,
    handlers=[
        logging.FileHandler(config.LOGS_DIR / f"2_convert_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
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

def format_choices(choices):
    """Format choices as A) ... B) ... C) ... D) ..."""
    labels = ['A', 'B', 'C', 'D', 'E']
    formatted = []
    for i, choice in enumerate(choices[:len(labels)]):
        formatted.append(f"{labels[i]}) {choice}")
    return "\n".join(formatted)

# Add retry decorator with exponential backoff
@retry(
    retry=retry_if_exception_type((RateLimitError, APIError)),
    wait=wait_random_exponential(min=1, max=60),
    stop=stop_after_attempt(6),
    before_sleep=lambda retry_state: logger.info(
        f"Rate limit hit, retrying in {retry_state.next_action.sleep} seconds..."
    )
)
def call_openai_api(prompt):
    """
    Call OpenAI API with retry logic
    """
    response = client.chat.completions.create(
        model=config.OPENAI_MODEL,
        messages=[
            {"role": "system", "content": "You are a helpful assistant that converts multiple-choice questions to open-ended format."},
            {"role": "user", "content": prompt}
        ],
        temperature=config.OPENAI_TEMPERATURE,
        max_tokens=config.OPENAI_MAX_TOKENS
    )
    return response

def convert_mcq_to_openended(question_data):
   
    try:
        # Format the prompt
        prompt = config.CONVERSION_PROMPT_TEMPLATE.format(
            question=question_data["question"],
            choices=format_choices(question_data["choices"])
        )

        # Call OpenAI API with retry logic
        response = call_openai_api(prompt)
        
        converted_question = response.choices[0].message.content.strip()
        tokens_used = response.usage.total_tokens

        return {
            "success": True,
            "converted_question": converted_question,
            "tokens_used": tokens_used,
            "error": None
        }

    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error converting question {question_data.get('id', 'unknown')}: {error_msg}")
        
        # Check if it's a quota error
        if "insufficient_quota" in error_msg.lower():
            logger.critical("INSUFFICIENT QUOTA ERROR - Please add credits to your OpenAI account!")
            logger.critical("Visit: https://platform.openai.com/account/billing")
            
        return {
            "success": False,
            "converted_question": None,
            "tokens_used": 0,
            "error": error_msg
        }

def process_dataset(input_file, output_file, resume_from_id=None):
   
    logger.info(f"Loading data from {input_file}...")
    questions = load_jsonl(input_file)
    logger.info(f"Loaded {len(questions)} questions")

    # Load existing progress if resuming
    processed_ids = set()
    if output_file.exists() and resume_from_id:
        with open(output_file, 'r') as f:
            for line in f:
                record = json.loads(line)
                processed_ids.add(record['id'])
        logger.info(f"Resuming from {len(processed_ids)} already processed questions")

    converted_data = []
    total_tokens = 0
    successful_conversions = 0
    failed_conversions = 0

    logger.info("Starting conversion process...")
    
    # Open file in append mode if resuming
    file_mode = 'a' if resume_from_id else 'w'
    
    with open(output_file, file_mode) as f:
        for question_data in tqdm(questions, desc="Converting questions"):
            # Skip if already processed
            if question_data['id'] in processed_ids:
                continue
                
            # Convert question
            conversion_result = convert_mcq_to_openended(question_data)

            # Create output record
            output_record = {
                "id": question_data["id"],
                "source": question_data["source"],
                "original_question": question_data["question"],
                "original_choices": question_data["choices"],
                "correct_answer_index": question_data["correct_answer"],
                "correct_answer_text": question_data["correct_answer_text"],
                "converted_question": conversion_result["converted_question"],
                "conversion_success": conversion_result["success"],
                "conversion_error": conversion_result["error"],
                "tokens_used": conversion_result["tokens_used"],
                "timestamp": datetime.now().isoformat()
            }

            # Write immediately to preserve progress
            f.write(json.dumps(output_record) + '\n')
            f.flush()

            # Update statistics
            total_tokens += conversion_result["tokens_used"]
            if conversion_result["success"]:
                successful_conversions += 1
            else:
                failed_conversions += 1
                
                # Stop if we hit quota errors repeatedly
                if "insufficient_quota" in str(conversion_result["error"]).lower():
                    logger.critical("Stopping due to quota error. Fix billing and re-run with resume option.")
                    break

            # Adaptive delay based on rate limits
            time.sleep(0.5)  # Increased from 0.1 to be safer

    stats = {
        "total_questions": len(questions),
        "successful_conversions": successful_conversions,
        "failed_conversions": failed_conversions,
        "total_tokens": total_tokens,
        "estimated_cost_usd": round((total_tokens * 0.6 * 0.0015 / 1000) + (total_tokens * 0.4 * 0.002 / 1000), 4)
    }

    return stats

def main():
    """Main execution function"""
    logger.info("="*50)
    logger.info("Starting Question Conversion Process")
    logger.info(f"Model: {config.OPENAI_MODEL}")
    logger.info(f"Temperature: {config.OPENAI_TEMPERATURE}")
    logger.info("="*50)

    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        logger.error("OPENAI_API_KEY not found in environment variables!")
        logger.error("Please create a .env file with your API key")
        return

    try:
        # Process combined dataset
        input_file = config.RAW_DATA_DIR / "combined_raw.jsonl"
        output_file = config.CONVERTED_DATA_DIR / "converted_questions.jsonl"

        if not input_file.exists():
            logger.error(f"Input file not found: {input_file}")
            logger.error("Please run 1_download_data.py first")
            return

        stats = process_dataset(input_file, output_file)

        # Print summary
        logger.info("="*50)
        logger.info("Conversion Complete!")
        logger.info(f"Total Questions: {stats['total_questions']}")
        logger.info(f"Successful: {stats['successful_conversions']}")
        logger.info(f"Failed: {stats['failed_conversions']}")
        logger.info(f"Total Tokens Used: {stats['total_tokens']:,}")
        logger.info(f"Estimated Cost: ${stats['estimated_cost_usd']:.4f}")
        logger.info(f"Output saved to: {output_file}")
        logger.info("="*50)

        # Save stats
        stats_file = config.CONVERTED_DATA_DIR / "conversion_stats.json"
        with open(stats_file, 'w') as f:
            json.dump(stats, f, indent=2)
        logger.info(f"Statistics saved to: {stats_file}")

    except Exception as e:
        logger.error(f"Fatal error in main execution: {e}")
        raise

if __name__ == "__main__":
    main()
