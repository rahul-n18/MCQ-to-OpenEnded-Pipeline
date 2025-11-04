#Download data from MMLU-Science and CommonsenseQA datasets

import json
import logging
import random
from datetime import datetime
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent))

from datasets import load_dataset
from tqdm import tqdm
import config

# Setup logging
logging.basicConfig(
    level=config.LOG_LEVEL,
    format=config.LOG_FORMAT,
    handlers=[
        logging.FileHandler(config.LOGS_DIR / f"1_download_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def download_mmlu_science(num_samples=250, seed=42):
    
    logger.info(f"Downloading MMLU dataset (subset: {config.MMLU_SUBSET})...")

    try:
        # Load MMLU dataset
        dataset = load_dataset(config.MMLU_DATASET, config.MMLU_SUBSET, split="test")
        logger.info(f"Loaded {len(dataset)} questions from MMLU")

        # Set seed and sample
        random.seed(seed)
        indices = random.sample(range(len(dataset)), min(num_samples, len(dataset)))

        questions = []
        for idx in tqdm(indices, desc="Processing MMLU questions"):
            item = dataset[idx]

            # Format question
            formatted_q = {
                "id": f"mmlu_{idx}",
                "source": "mmlu_science",
                "question": item["question"],
                "choices": item["choices"],
                "correct_answer": item["answer"],  # Index of correct answer
                "correct_answer_text": item["choices"][item["answer"]],
                "timestamp": datetime.now().isoformat()
            }
            questions.append(formatted_q)

        logger.info(f"Successfully processed {len(questions)} MMLU questions")
        return questions

    except Exception as e:
        logger.error(f"Error downloading MMLU data: {e}")
        raise


def download_commonsense_qa(num_samples=250, seed=42):
    
    logger.info(f"Downloading CommonsenseQA dataset...")

    try:
        # Load CommonsenseQA dataset
        dataset = load_dataset(config.COMMONSENSE_DATASET, split="train")
        logger.info(f"Loaded {len(dataset)} questions from CommonsenseQA")

        # Set seed and sample
        random.seed(seed)
        indices = random.sample(range(len(dataset)), min(num_samples, len(dataset)))

        questions = []
        for idx in tqdm(indices, desc="Processing CommonsenseQA questions"):
            item = dataset[idx]

            # Format question
            # Get the choice texts directly (already a list)
            choices = item["choices"]["text"]

            # If you need labels paired with texts:
            labels = item["choices"]["label"]
            choices_with_labels = list(zip(labels, choices))

            correct_idx = item["choices"]["label"].index(item["answerKey"])

            formatted_q = {
                "id": f"commonsense_{idx}",
                "source": "commonsense_qa",
                "question": item["question"],
                "choices": choices,
                "correct_answer": correct_idx,
                "correct_answer_text": choices[correct_idx],
                "timestamp": datetime.now().isoformat()
            }
            questions.append(formatted_q)

        logger.info(f"Successfully processed {len(questions)} CommonsenseQA questions")
        return questions

    except Exception as e:
        logger.error(f"Error downloading CommonsenseQA data: {e}")
        raise


def save_to_jsonl(data, filepath):
    """Save data to JSONL format"""
    with open(filepath, 'w') as f:
        for item in data:
            f.write(json.dumps(item) + '\n')
    logger.info(f"Saved {len(data)} items to {filepath}")


def main():
    """Main execution function"""
    logger.info("="*50)
    logger.info("Starting Data Download Process")
    logger.info(f"Random Seed: {config.RANDOM_SEED}")
    logger.info(f"Target: {config.MMLU_SAMPLES} MMLU + {config.COMMONSENSE_SAMPLES} CommonsenseQA")
    logger.info("="*50)

    try:
        # Download datasets
        mmlu_questions = download_mmlu_science(
            num_samples=config.MMLU_SAMPLES,
            seed=config.RANDOM_SEED
        )

        commonsense_questions = download_commonsense_qa(
            num_samples=config.COMMONSENSE_SAMPLES,
            seed=config.RANDOM_SEED
        )

        # Save to separate files
        mmlu_file = config.RAW_DATA_DIR / "mmlu_science_raw.jsonl"
        commonsense_file = config.RAW_DATA_DIR / "commonsense_qa_raw.jsonl"
        combined_file = config.RAW_DATA_DIR / "combined_raw.jsonl"

        save_to_jsonl(mmlu_questions, mmlu_file)
        save_to_jsonl(commonsense_questions, commonsense_file)
        save_to_jsonl(mmlu_questions + commonsense_questions, combined_file)

        # Summary
        logger.info("="*50)
        logger.info("Download Complete!")
        logger.info(f"MMLU Science: {len(mmlu_questions)} questions")
        logger.info(f"CommonsenseQA: {len(commonsense_questions)} questions")
        logger.info(f"Total: {len(mmlu_questions) + len(commonsense_questions)} questions")
        logger.info(f"Files saved in: {config.RAW_DATA_DIR}")
        logger.info("="*50)

    except Exception as e:
        logger.error(f"Fatal error in main execution: {e}")
        raise


if __name__ == "__main__":
    main()
