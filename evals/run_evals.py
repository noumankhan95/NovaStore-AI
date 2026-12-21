from dotenv import load_dotenv

load_dotenv()

import argparse
import asyncio

from langsmith import Client, aevaluate

from evals.dataset import EXAMPLES
from evals.evaluators import (
    answer_correct,
    category_correct,
    pause_correct,
    source_correct,
    tool_correct,
)
from evals.target import target_function

DATASET_NAME = "supportai-eval"


def ensure_dataset(client: Client, reset: bool) -> None:
    """Make sure the dataset exists in LangSmith, uploading it from dataset.py if needed."""
    if reset and client.has_dataset(dataset_name=DATASET_NAME):
        client.delete_dataset(dataset_name=DATASET_NAME)
        print(f"Deleted old dataset '{DATASET_NAME}'.")

    if client.has_dataset(dataset_name=DATASET_NAME):
        print(f"Using existing dataset '{DATASET_NAME}'.")
        return

    client.create_dataset(
        DATASET_NAME,
        description="SupportAI agent: tool choice, approval pauses, categories, sources and answer correctness.",
    )
    client.create_examples(dataset_name=DATASET_NAME, examples=EXAMPLES)
    print(f"Created dataset '{DATASET_NAME}' with {len(EXAMPLES)} examples.")


async def main(prefix: str, reset: bool) -> None:
    client = Client()
    ensure_dataset(client, reset)

    await aevaluate(
        target_function,
        data=DATASET_NAME,
        evaluators=[
            pause_correct,
            tool_correct,
            category_correct,
            source_correct,
            answer_correct,
        ], # pyright: ignore[reportArgumentType]
        experiment_prefix=prefix,
        metadata={"agent_model": "gpt-4.1-mini", "judge_model": "gpt-4.1-mini"},
        max_concurrency=2,
        client=client,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run SupportAI evaluations in LangSmith.")
    parser.add_argument("--prefix", default="baseline", help="Name for this experiment.")
    parser.add_argument("--reset", action="store_true", help="Delete and re-upload the dataset from dataset.py.")
    args = parser.parse_args()

    asyncio.run(main(args.prefix, args.reset))
