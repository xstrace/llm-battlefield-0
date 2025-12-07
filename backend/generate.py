#!/usr/bin/env python3
"""CLI tool to generate results from all models for all questions.

Results are saved directly to the frontend public folder for static hosting.
Features:
- Real-time progress output
- Parallel API calls for faster generation
- Colored terminal output
"""

import asyncio
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from config import get_config
from openrouter import call_all_models, call_single_model
import httpx

# Save results to frontend public folder for static hosting
FRONTEND_PUBLIC = Path(__file__).parent.parent / "frontend" / "public"
RESULTS_FILE = FRONTEND_PUBLIC / "results.json"
CONFIG_FILE = FRONTEND_PUBLIC / "config.json"

# ANSI colors
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'


def format_duration(ms: int) -> str:
    """Format duration in human readable format."""
    if ms < 1000:
        return f"{ms}ms"
    elif ms < 60000:
        return f"{ms/1000:.1f}s"
    else:
        return f"{ms/60000:.1f}m"


def print_header():
    """Print fancy header."""
    print(f"\n{Colors.BOLD}{Colors.CYAN}╔══════════════════════════════════════════════════════════════╗{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.CYAN}║{Colors.ENDC}  {Colors.BOLD}⚔️  LLM Battlefield - Result Generator{Colors.ENDC}                     {Colors.BOLD}{Colors.CYAN}║{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.CYAN}╚══════════════════════════════════════════════════════════════╝{Colors.ENDC}\n")


async def generate_for_question(client, question, models, question_idx, total_questions):
    """Generate results for a single question with real-time progress."""
    print(f"\n{Colors.BOLD}[{question_idx}/{total_questions}] 📝 {question.title}{Colors.ENDC}")
    print(f"    {Colors.DIM}Type: {question.type} | Models: {len(models)}{Colors.ENDC}")
    
    start_time = time.time()
    results = []
    completed = 0
    
    # Create tasks for all models
    async def call_with_progress(model):
        nonlocal completed
        result = await call_single_model(client, model, question)
        completed += 1
        
        # Print progress
        status = f"{Colors.GREEN}✓{Colors.ENDC}" if result.success else f"{Colors.RED}✗{Colors.ENDC}"
        time_str = format_duration(result.duration_ms)
        progress = f"[{completed}/{len(models)}]"
        
        if result.success:
            print(f"    {Colors.DIM}{progress}{Colors.ENDC} {status} {result.model_name}: {Colors.CYAN}{time_str}{Colors.ENDC}")
        else:
            error_short = result.error[:40] + "..." if len(result.error) > 40 else result.error
            print(f"    {Colors.DIM}{progress}{Colors.ENDC} {status} {result.model_name}: {Colors.RED}{error_short}{Colors.ENDC}")
        
        return result
    
    # Run all models in parallel
    tasks = [call_with_progress(model) for model in models]
    results = await asyncio.gather(*tasks)
    
    # Summary
    total_time = time.time() - start_time
    success_count = sum(1 for r in results if r.success)
    print(f"    {Colors.BOLD}Summary:{Colors.ENDC} {Colors.GREEN}{success_count}/{len(results)} successful{Colors.ENDC} in {Colors.CYAN}{total_time:.1f}s{Colors.ENDC}")
    
    return [r.to_dict() for r in results]


async def generate_all_results(parallel_questions: bool = False):
    """Generate results for all questions from all models."""
    config = get_config()
    all_results = {}
    
    print_header()
    print(f"  {Colors.BOLD}Configuration:{Colors.ENDC}")
    print(f"    • Models: {Colors.CYAN}{len(config.models)}{Colors.ENDC}")
    print(f"    • Questions: {Colors.CYAN}{len(config.questions)}{Colors.ENDC}")
    print(f"    • Started: {Colors.DIM}{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.ENDC}")
    print(f"\n{Colors.DIM}{'─' * 64}{Colors.ENDC}")
    
    overall_start = time.time()
    
    async with httpx.AsyncClient() as client:
        if parallel_questions:
            # Run all questions in parallel (faster but more API load)
            print(f"\n  {Colors.YELLOW}⚡ Running all questions in parallel...{Colors.ENDC}")
            tasks = [
                generate_for_question(client, q, config.models, i, len(config.questions))
                for i, q in enumerate(config.questions, 1)
            ]
            results_list = await asyncio.gather(*tasks)
            for q, r in zip(config.questions, results_list):
                all_results[q.id] = r
        else:
            # Run questions sequentially (models still parallel)
            for i, question in enumerate(config.questions, 1):
                results = await generate_for_question(
                    client, question, config.models, i, len(config.questions)
                )
                all_results[question.id] = results
    
    overall_time = time.time() - overall_start
    
    # Ensure frontend public folder exists
    FRONTEND_PUBLIC.mkdir(parents=True, exist_ok=True)
    
    # Save results
    print(f"\n{Colors.DIM}{'─' * 64}{Colors.ENDC}")
    print(f"\n  {Colors.BOLD}💾 Saving files...{Colors.ENDC}")
    
    with open(RESULTS_FILE, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    print(f"    • Results: {Colors.DIM}{RESULTS_FILE}{Colors.ENDC}")
    
    # Also save config for frontend
    config_data = {
        "models": [m.model_dump() for m in config.models],
        "questions": [q.model_dump() for q in config.questions]
    }
    
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config_data, f, ensure_ascii=False, indent=2)
    print(f"    • Config: {Colors.DIM}{CONFIG_FILE}{Colors.ENDC}")
    
    # Final summary
    total_success = sum(
        sum(1 for r in results if r.get("success", False))
        for results in all_results.values()
    )
    total_calls = sum(len(results) for results in all_results.values())
    
    print(f"\n{Colors.BOLD}{Colors.GREEN}✅ Generation complete!{Colors.ENDC}")
    print(f"    • Total: {Colors.GREEN}{total_success}/{total_calls}{Colors.ENDC} successful API calls")
    print(f"    • Time: {Colors.CYAN}{format_duration(int(overall_time * 1000))}{Colors.ENDC}")
    print(f"\n  {Colors.DIM}Next steps:{Colors.ENDC}")
    print(f"    {Colors.CYAN}cd frontend && npm run build{Colors.ENDC}")
    print(f"    {Colors.DIM}# Deploy 'dist/' folder to GitHub Pages{Colors.ENDC}\n")
    
    return all_results


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Generate LLM Battlefield results for static hosting",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python generate.py              Generate all results (questions sequential)
  python generate.py --parallel   Generate with all questions in parallel (faster)
  python generate.py --check      Check if results exist
        """
    )
    parser.add_argument(
        "--check", 
        action="store_true",
        help="Check if results file exists and show summary"
    )
    parser.add_argument(
        "--parallel",
        action="store_true", 
        help="Run all questions in parallel (faster but more API load)"
    )
    
    args = parser.parse_args()
    
    if args.check:
        if RESULTS_FILE.exists():
            with open(RESULTS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            print(f"{Colors.GREEN}✅ Results file exists:{Colors.ENDC} {RESULTS_FILE}")
            print(f"   Questions: {len(data)}")
            for qid, results in data.items():
                success = sum(1 for r in results if r.get("success", False))
                status = f"{Colors.GREEN}✓{Colors.ENDC}" if success == len(results) else f"{Colors.YELLOW}!{Colors.ENDC}"
                print(f"   {status} {qid}: {success}/{len(results)} successful")
        else:
            print(f"{Colors.RED}❌ No results file found{Colors.ENDC}")
            print(f"   Run '{Colors.CYAN}python generate.py{Colors.ENDC}' to generate results")
            sys.exit(1)
    else:
        asyncio.run(generate_all_results(parallel_questions=args.parallel))


if __name__ == "__main__":
    main()
