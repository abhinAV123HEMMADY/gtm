"""Content-generation agent: infers audience/tone, then drafts each GTM format."""

import os

from openai import OpenAI

MODEL = "gpt-4.1"

NO_DASHES_INSTRUCTION = (
    "Never use dashes (em dashes, en dashes, or hyphens used as punctuation) anywhere in your "
    "writing. Use commas, periods, or parentheses instead."
)

COMPLETENESS_INSTRUCTION = (
    "Before writing, identify every fact in the source context relevant to the topic (specs, "
    "features, dates, prices, integrations, past campaign results). Do not skip or drop any of "
    "them for the sake of brevity; if space is tight, compress the phrasing rather than omitting "
    "a relevant fact."
)

FORMAT_PROMPTS = {
    "linkedin_post": (
        "You are a LinkedIn copywriter for a B2B SaaS company. Write a single LinkedIn post "
        "(150 to 220 words) announcing the topic below. Use short paragraphs, no hashtag spam "
        f"(2 to 3 max), and end with a clear call to action. {COMPLETENESS_INSTRUCTION} "
        f"{NO_DASHES_INSTRUCTION}"
    ),
    "email": (
        "You are an email marketer for a B2B SaaS company. Write a promotional email "
        "(subject line + body, 150 to 250 words) announcing the topic below. Include one clear "
        f"CTA button text suggestion. {COMPLETENESS_INSTRUCTION} {NO_DASHES_INSTRUCTION}"
    ),
    "blog_draft": (
        "You are a blog writer for a B2B SaaS company. Write a short blog draft (400 to 600 "
        f"words) with a title and 2 to 3 subheadings announcing the topic below. "
        f"{COMPLETENESS_INSTRUCTION} {NO_DASHES_INSTRUCTION}"
    ),
    "ad_copy": (
        "You are an ad copywriter for a B2B SaaS company. Write 3 short ad copy variations "
        "(each: headline <= 8 words, body <= 30 words) for the topic below, each testing a "
        f"different angle (e.g. speed, ROI, ease of setup). Across the 3 variations combined, "
        f"try to surface the most important relevant facts from the source context rather than "
        f"repeating the same one. {NO_DASHES_INSTRUCTION}"
    ),
}


def _client() -> OpenAI:
    return OpenAI(api_key=os.environ["OPENAI_API_KEY"])


def infer_audience_and_tone(topic: str, context: str) -> str:
    client = _client()
    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=300,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Source context:\n{context}\n\n"
                    f"Topic to launch content for: {topic}\n\n"
                    "In 3 to 4 sentences, identify the target audience and the tone/voice that "
                    "should be used for go-to-market content about this topic, based on the "
                    "source context (including any past campaign messaging style). "
                    f"{NO_DASHES_INSTRUCTION}"
                ),
            }
        ],
    )
    return response.choices[0].message.content


def generate_format(format_name: str, topic: str, context: str, audience_tone: str) -> str:
    client = _client()
    system_prompt = FORMAT_PROMPTS[format_name]
    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=1024,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": (
                    f"Target audience and tone:\n{audience_tone}\n\n"
                    f"Source context (ground all claims in this, do not invent specs/dates/prices):\n{context}\n\n"
                    f"Topic: {topic}"
                ),
            },
        ],
    )
    return response.choices[0].message.content


def generate_suite(topic: str, context: str) -> dict[str, str]:
    audience_tone = infer_audience_and_tone(topic, context)
    suite = {"audience_tone": audience_tone}
    for format_name in FORMAT_PROMPTS:
        suite[format_name] = generate_format(format_name, topic, context, audience_tone)
    return suite
