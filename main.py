"""CLI orchestrator: read doc -> generate -> review -> write output/sample_suite.md."""

import sys
from pathlib import Path

from dotenv import load_dotenv

from document import extract_text
from generate import generate_suite
from review import review_suite

OUTPUT_PATH = Path(__file__).parent / "output" / "sample_suite.md"


def main() -> None:
    load_dotenv()

    if len(sys.argv) < 3:
        print('Usage: python main.py <source_doc_path> "<product/feature/event topic>"')
        sys.exit(1)
    doc_path = Path(sys.argv[1])
    topic = sys.argv[2]

    print(f"Reading source document: {doc_path}")
    context = extract_text(doc_path.read_bytes(), doc_path.name)

    print("Generating content suite...")
    suite = generate_suite(topic, context)

    print("Running review/critique pass...")
    final = review_suite(topic, context, suite)

    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    OUTPUT_PATH.write_text(
        f"# GTM Content Suite: {topic}\n\n"
        f"## Target Audience & Tone\n{suite['audience_tone']}\n\n"
        f"{final}\n"
    )
    print(f"\nDone. Final suite written to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
