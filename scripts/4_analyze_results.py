

import json
import logging
from datetime import datetime
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))

import pandas as pd
import matplotlib.pyplot as plt
import config

# Setup logging
logging.basicConfig(
    level=config.LOG_LEVEL,
    format=config.LOG_FORMAT,
    handlers=[
        logging.FileHandler(config.LOGS_DIR / f"4_analyze_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def load_jsonl(filepath):
    """Load data from JSONL file"""
    data = []
    with open(filepath, 'r') as f:
        for line in f:
            data.append(json.loads(line.strip()))
    return data


def analyze_by_domain(validation_results):
    """
    Analyze results by source domain (MMLU vs CommonsenseQA)

    Args:
        validation_results: List of validation result dictionaries

    Returns:
        Dictionary with domain-specific statistics
    """
    domain_stats = {}

    for source in ["mmlu_science", "commonsense_qa"]:
        source_data = [r for r in validation_results if r["source"] == source]

        if not source_data:
            continue

        # Filter successful validations
        validated = [r for r in source_data if r.get("validation_success", False)]
        matched = [r for r in validated if r.get("is_match", False)]

        domain_stats[source] = {
            "total_questions": len(source_data),
            "conversion_success": len([r for r in source_data if r.get("conversion_success", False)]),
            "validated": len(validated),
            "matched": len(matched),
            "accuracy": round(len(matched) / len(validated) * 100, 2) if validated else 0
        }

    return domain_stats


def generate_reproducibility_report():
    """
    Generate comprehensive reproducibility report

    Returns:
        Dictionary with reproducibility information
    """
    import sys
    import platform

    report = {
        "timestamp": datetime.now().isoformat(),
        "configuration": {
            "random_seed": config.RANDOM_SEED,
            "openai_model": config.OPENAI_MODEL,
            "temperature": config.OPENAI_TEMPERATURE,
            "validation_temperature": config.VALIDATION_TEMPERATURE,
            "mmlu_samples": config.MMLU_SAMPLES,
            "commonsense_samples": config.COMMONSENSE_SAMPLES,
            "validation_sample_size": config.VALIDATION_SAMPLE_SIZE
        },
        "environment": {
            "python_version": sys.version,
            "platform": platform.platform(),
            "architecture": platform.machine()
        },
        "datasets": {
            "mmlu": config.MMLU_DATASET,
            "mmlu_subset": config.MMLU_SUBSET,
            "commonsense": config.COMMONSENSE_DATASET
        }
    }

    return report


def create_visualizations(domain_stats, output_dir):
    """
    Create visualizations of results

    Args:
        domain_stats: Dictionary with domain-specific statistics
        output_dir: Directory to save visualizations
    """
    # Create accuracy comparison bar chart
    plt.figure(figsize=(10, 6))

    domains = list(domain_stats.keys())
    accuracies = [domain_stats[d]["accuracy"] for d in domains]

    plt.bar(domains, accuracies, color=['#3498db', '#e74c3c'])
    plt.xlabel('Domain')
    plt.ylabel('Accuracy (%)')
    plt.title('Answer Validation Accuracy by Domain')
    plt.ylim(0, 100)

    for i, v in enumerate(accuracies):
        plt.text(i, v + 2, f"{v:.1f}%", ha='center', fontweight='bold')

    plt.tight_layout()
    plt.savefig(output_dir / "accuracy_by_domain.png", dpi=300, bbox_inches='tight')
    logger.info(f"Saved accuracy chart to {output_dir / 'accuracy_by_domain.png'}")
    plt.close()

    # Create conversion success chart
    plt.figure(figsize=(10, 6))

    conversion_rates = [
        domain_stats[d]["conversion_success"] / domain_stats[d]["total_questions"] * 100
        for d in domains
    ]

    plt.bar(domains, conversion_rates, color=['#2ecc71', '#f39c12'])
    plt.xlabel('Domain')
    plt.ylabel('Conversion Success Rate (%)')
    plt.title('MCQ to Open-Ended Conversion Success Rate')
    plt.ylim(0, 100)

    for i, v in enumerate(conversion_rates):
        plt.text(i, v + 2, f"{v:.1f}%", ha='center', fontweight='bold')

    plt.tight_layout()
    plt.savefig(output_dir / "conversion_success_rate.png", dpi=300, bbox_inches='tight')
    logger.info(f"Saved conversion chart to {output_dir / 'conversion_success_rate.png'}")
    plt.close()


def generate_summary_report(domain_stats, reproducibility_report, output_file):
    """
    Generate comprehensive summary report

    Args:
        domain_stats: Domain-specific statistics
        reproducibility_report: Reproducibility information
        output_file: Path to save report
    """
    report = {
        "analysis_timestamp": datetime.now().isoformat(),
        "reproducibility": reproducibility_report,
        "overall_statistics": {
            "total_questions": sum(d["total_questions"] for d in domain_stats.values()),
            "total_validated": sum(d["validated"] for d in domain_stats.values()),
            "total_matched": sum(d["matched"] for d in domain_stats.values()),
            "overall_accuracy": round(
                sum(d["matched"] for d in domain_stats.values()) /
                sum(d["validated"] for d in domain_stats.values()) * 100, 2
            ) if sum(d["validated"] for d in domain_stats.values()) > 0 else 0
        },
        "domain_statistics": domain_stats
    }

    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2)

    logger.info(f"Summary report saved to {output_file}")
    return report


def print_summary(report):
    """Print formatted summary to console"""
    logger.info("="*60)
    logger.info("PIPELINE ANALYSIS SUMMARY")
    logger.info("="*60)

    logger.info("\n--- Overall Statistics ---")
    overall = report["overall_statistics"]
    logger.info(f"Total Questions Processed: {overall['total_questions']}")
    logger.info(f"Successfully Validated: {overall['total_validated']}")
    logger.info(f"Matched Answers: {overall['total_matched']}")
    logger.info(f"Overall Accuracy: {overall['overall_accuracy']:.2f}%")

    logger.info("\n--- Domain-Specific Results ---")
    for domain, stats in report["domain_statistics"].items():
        logger.info(f"\n{domain.upper()}:")
        logger.info(f"  Total Questions: {stats['total_questions']}")
        logger.info(f"  Conversion Success: {stats['conversion_success']}")
        logger.info(f"  Validated: {stats['validated']}")
        logger.info(f"  Matched: {stats['matched']}")
        logger.info(f"  Accuracy: {stats['accuracy']:.2f}%")

    logger.info("\n--- Reproducibility Information ---")
    config_info = report["reproducibility"]["configuration"]
    logger.info(f"Random Seed: {config_info['random_seed']}")
    logger.info(f"OpenAI Model: {config_info['openai_model']}")
    logger.info(f"Temperature: {config_info['temperature']}")
    logger.info(f"Validation Temperature: {config_info['validation_temperature']}")

    logger.info("\n--- Estimated Costs ---")
    # Load cost statistics from previous steps
    conversion_stats_file = config.CONVERTED_DATA_DIR / "conversion_stats.json"
    validation_stats_file = config.VALIDATION_DATA_DIR / "validation_stats.json"

    total_cost = 0.0
    if conversion_stats_file.exists():
        with open(conversion_stats_file, 'r') as f:
            conversion_stats = json.load(f)
            total_cost += conversion_stats.get("estimated_cost_usd", 0)
            logger.info(f"Conversion Cost: ${conversion_stats.get('estimated_cost_usd', 0):.4f}")

    if validation_stats_file.exists():
        with open(validation_stats_file, 'r') as f:
            validation_stats = json.load(f)
            total_cost += validation_stats.get("estimated_cost_usd", 0)
            logger.info(f"Validation Cost: ${validation_stats.get('estimated_cost_usd', 0):.4f}")

    logger.info(f"Total Estimated Cost: ${total_cost:.4f}")

    logger.info("\n" + "="*60)


def main():
    """Main execution function"""
    logger.info("="*50)
    logger.info("Starting Results Analysis")
    logger.info("="*50)

    try:
        # Load validation results
        validation_file = config.VALIDATION_DATA_DIR / "validation_results.jsonl"

        if not validation_file.exists():
            logger.error(f"Validation results not found: {validation_file}")
            logger.error("Please run 3_validate_answers.py first")
            return

        logger.info(f"Loading validation results from {validation_file}...")
        validation_results = load_jsonl(validation_file)
        logger.info(f"Loaded {len(validation_results)} validation results")

        # Analyze by domain
        logger.info("\nAnalyzing results by domain...")
        domain_stats = analyze_by_domain(validation_results)

        # Generate reproducibility report
        logger.info("Generating reproducibility report...")
        reproducibility_report = generate_reproducibility_report()

        # Create visualizations
        logger.info("Creating visualizations...")
        viz_output_dir = config.VALIDATION_DATA_DIR
        create_visualizations(domain_stats, viz_output_dir)

        # Generate summary report
        logger.info("Generating summary report...")
        summary_file = config.VALIDATION_DATA_DIR / "analysis_summary.json"
        report = generate_summary_report(domain_stats, reproducibility_report, summary_file)

        # Print summary
        print_summary(report)

        logger.info("="*50)
        logger.info("Analysis Complete!")
        logger.info(f"All results saved in: {config.VALIDATION_DATA_DIR}")
        logger.info("="*50)

    except Exception as e:
        logger.error(f"Fatal error in main execution: {e}")
        raise


if __name__ == "__main__":
    main()
