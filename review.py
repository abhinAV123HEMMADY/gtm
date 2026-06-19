"""Review agent: critiques the generated suite for grounding, tone consistency, and CTA strength."""

import os

from openai import OpenAI

from generate import MODEL

REVIEW_SYSTEM_PROMPT = (
    "You are a meticulous GTM content reviewer. You will be given source context and four "
    "drafted content pieces (LinkedIn post, email, blog draft, ad copy). Check each piece for: "
    "(1) factual grounding, flag any claim, date, spec, or price not supported by the source "
    "context; (2) tone consistency across all four pieces; (3) CTA clarity and strength; "
    "(4) completeness, compare each draft against the full source context and flag any fact "
    "relevant to the topic (a spec, feature, date, price, integration, or past campaign result) "
    "that the draft dropped or missed. "
    "Then output a revised, improved version of each piece that fixes every issue you flagged, "
    "including adding back any missing relevant facts (compress phrasing rather than omitting "
    "them, except where the format's word limit makes that truly impossible). Never use dashes "
    "(em dashes, en dashes, or hyphens used as punctuation) anywhere in your writing, including "
    "the revised pieces; use commas, periods, or parentheses instead. "
    "Respond in this exact format:\n\n"
    "## Critique Notes\n<your critique as a short bulleted list>\n\n"
    "## Revised LinkedIn Post\n<revised text>\n\n"
    "## Revised Email\n<revised text>\n\n"
    "## Revised Blog Draft\n<revised text>\n\n"
    "## Revised Ad Copy\n<revised text>"
)


def review_suite(topic: str, context: str, suite: dict[str, str]) -> str:
    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    drafts = (
        f"### LinkedIn Post\n{suite['linkedin_post']}\n\n"
        f"### Email\n{suite['email']}\n\n"
        f"### Blog Draft\n{suite['blog_draft']}\n\n"
        f"### Ad Copy\n{suite['ad_copy']}"
    )
    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=4096,
        messages=[
            {"role": "system", "content": REVIEW_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Topic: {topic}\n\n"
                    f"Source context:\n{context}\n\n"
                    f"Target audience and tone:\n{suite['audience_tone']}\n\n"
                    f"Drafted content:\n{drafts}"
                ),
            },
        ],
    )
    return response.choices[0].message.content
