#!/usr/bin/env python3
"""
Script to fix incorrect ground truth answers in the dataset
This addresses known errors in the MMLU dataset
"""

import json
import logging
from pathlib import Path
import sys

# Add project root to path
sys.path.append(str(Path(__file__).parent))

import config

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def fix_mmlu_data():
    """Fix known incorrect answers in MMLU dataset"""
    
    # Known corrections for MMLU dataset
    corrections = {
        # Question about coelom - Porifera is wrong, Annelida is correct
        "Organisms in which of the following phyla have a true coelom?": {
            "correct_answer": 2,  # Change from 1 (Porifera) to 2 (Annelida)
            "correct_answer_text": "Annelida"
        }
    }
    
    input_file = config.RAW_DATA_DIR / "mmlu_science_raw.jsonl"
    output_file = config.RAW_DATA_DIR / "mmlu_science_raw_fixed.jsonl"
    
    if not input_file.exists():
        logger.error(f"Input file not found: {input_file}")
        return False
    
    logger.info(f"Fixing MMLU data from {input_file} to {output_file}")
    
    fixed_count = 0
    total_count = 0
    
    with open(input_file, 'r') as infile, open(output_file, 'w') as outfile:
        for line in infile:
            data = json.loads(line.strip())
            total_count += 1
            
            # Check if this question needs correction
            question = data.get('question', '')
            if question in corrections:
                correction = corrections[question]
                logger.info(f"Fixing question: {question[:50]}...")
                logger.info(f"  Old answer: {data.get('correct_answer_text')}")
                logger.info(f"  New answer: {correction['correct_answer_text']}")
                
                data['correct_answer'] = correction['correct_answer']
                data['correct_answer_text'] = correction['correct_answer_text']
                fixed_count += 1
            
            outfile.write(json.dumps(data) + '\n')
    
    logger.info(f"Fixed {fixed_count} out of {total_count} questions")
    return True

def fix_commonsense_data():
    """Fix any known incorrect answers in CommonsenseQA dataset"""
    
    # CommonsenseQA corrections (if any)
    corrections = {
        # Add any known corrections here
    }
    
    input_file = config.RAW_DATA_DIR / "commonsense_qa_raw.jsonl"
    output_file = config.RAW_DATA_DIR / "commonsense_qa_raw_fixed.jsonl"
    
    if not input_file.exists():
        logger.error(f"Input file not found: {input_file}")
        return False
    
    logger.info(f"Fixing CommonsenseQA data from {input_file} to {output_file}")
    
    fixed_count = 0
    total_count = 0
    
    with open(input_file, 'r') as infile, open(output_file, 'w') as outfile:
        for line in infile:
            data = json.loads(line.strip())
            total_count += 1
            
            # Check if this question needs correction
            question = data.get('question', '')
            if question in corrections:
                correction = corrections[question]
                logger.info(f"Fixing question: {question[:50]}...")
                logger.info(f"  Old answer: {data.get('correct_answer_text')}")
                logger.info(f"  New answer: {correction['correct_answer_text']}")
                
                data['correct_answer'] = correction['correct_answer']
                data['correct_answer_text'] = correction['correct_answer_text']
                fixed_count += 1
            
            outfile.write(json.dumps(data) + '\n')
    
    logger.info(f"Fixed {fixed_count} out of {total_count} questions")
    return True

def main():
    """Main execution function"""
    logger.info("="*50)
    logger.info("Fixing Ground Truth Data")
    logger.info("="*50)
    
    # Fix MMLU data
    if fix_mmlu_data():
        logger.info("MMLU data fixed successfully")
    else:
        logger.error("Failed to fix MMLU data")
        return
    
    # Fix CommonsenseQA data
    if fix_commonsense_data():
        logger.info("CommonsenseQA data fixed successfully")
    else:
        logger.error("Failed to fix CommonsenseQA data")
        return
    
    logger.info("="*50)
    logger.info("Ground truth data fixing complete!")
    logger.info("Next steps:")
    logger.info("1. Replace the original files with the fixed versions")
    logger.info("2. Re-run the conversion and validation pipeline")
    logger.info("="*50)

if __name__ == "__main__":
    main()
