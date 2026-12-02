from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader

import requests
import io
import re

from bs4 import BeautifulSoup


# ============================================================
# APP
# ============================================================

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# COLAB API
# ============================================================

COLAB_API_URL = (
    "YOUR_CLOUDFLARE_TUNNEL_URL"
)


# ============================================================
# HELPER FUNCTION
# ============================================================

def call_colab(prompt, max_new_tokens=500, timeout=180):
    response = requests.post(
        f"{COLAB_API_URL}/generate",
        json={
            "prompt": prompt,
            "max_new_tokens": max_new_tokens
        },
        timeout=timeout
    )

    response.raise_for_status()

    return response.json()


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():
    return {
        "message": "Summarization API is running"
    }


# ============================================================
# GENERAL TEXT
# ============================================================

@app.post("/summarize")
def summarize(text: str):

    try:

        if len(text.strip()) < 20:
            return {
                "success": False,
                "error": "Please enter some text to summarize."
            }

        prompt = f"""
Summarize the following text in ONE short paragraph of
3-4 sentences.

Rules:

- Use your own words.
- Use simple and clear language.
- Do not use bullet points.
- Do not add information that is not in the text.
- Cover the main idea and the most important details.

Text:

{text}
"""

        return call_colab(
            prompt,
            max_new_tokens=200,
            timeout=120
        )

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# NEWS ARTICLE
# ============================================================

@app.post("/summarize-news")
def summarize_news(url: str):

    try:

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/154.0.0.0 Safari/537.36"
            )
        }

        response = requests.get(
            url,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        # Remove unwanted page elements
        for tag in soup([
            "script",
            "style",
            "noscript",
            "header",
            "footer",
            "nav",
            "aside"
        ]):
            tag.decompose()

        # Prefer article paragraphs
        article = soup.find("article")

        if article:
            paragraphs = article.find_all("p")
        else:
            paragraphs = soup.find_all("p")

        text_parts = []

        for p in paragraphs:

            text = p.get_text(
                " ",
                strip=True
            )

            if text:
                text_parts.append(text)

        # Remove duplicate paragraphs
        unique_parts = []

        for part in text_parts:

            if part not in unique_parts:
                unique_parts.append(part)

        article_text = "\n".join(unique_parts)

        if len(article_text.strip()) < 200:

            return {
                "success": False,
                "error": (
                    "Could not extract enough article text "
                    "from this webpage."
                )
            }

        article_text = article_text[:30000]

        prompt = f"""
You are a neutral news summarizer.

Summarize ONLY the information contained in the article below.

Use exactly this structure:

## Headline Summary

Write 2-3 concise sentences explaining:

- who
- what
- when
- where
- why, if stated

## Key Points

Write 4-6 bullet points.

Each bullet must contain a different factual point.

## Context / Impact

Write 1-2 sentences describing consequences,
reactions, or context ONLY if they are explicitly
stated in the article.

Rules:

- Use only information from the article.
- Do not add outside information.
- Do not give opinions.
- Do not evaluate the event.
- Do not invent facts.
- Keep the summary concise.

ARTICLE:

{article_text}

"""

        return call_colab(
            prompt,
            max_new_tokens=500,
            timeout=180
        )

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# PDF TEXT EXTRACTION
# ============================================================

def extract_pdf_text(contents):

    reader = PdfReader(
        io.BytesIO(contents)
    )

    full_text_parts = []

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            full_text_parts.append(page_text)

    return "\n".join(full_text_parts)


# ============================================================
# CREATE SMART CHUNKS
# ============================================================

def create_chunks(
    text,
    chunk_size=14000,
    overlap=500
):

    chunks = []

    start = 0
    text_length = len(text)

    while start < text_length:

        end = min(
            start + chunk_size,
            text_length
        )

        chunk = text[start:end]

        if chunk.strip():
            chunks.append(chunk)

        if end >= text_length:
            break

        start = end - overlap

    return chunks


# ============================================================
# PDF DOCUMENT
# ============================================================

@app.post("/summarize-pdf")
async def summarize_pdf(
    file: UploadFile = File(...)
):

    try:

        # ----------------------------------------------------
        # CHECK FILE
        # ----------------------------------------------------

        if not file.filename.lower().endswith(".pdf"):

            return {
                "success": False,
                "error": "Please upload a PDF file."
            }

        contents = await file.read()

        # ----------------------------------------------------
        # EXTRACT TEXT
        # ----------------------------------------------------

        full_text = extract_pdf_text(contents)

        if len(full_text.strip()) < 100:

            return {
                "success": False,
                "error": (
                    "Could not extract enough text "
                    "from the PDF."
                )
            }

        # ----------------------------------------------------
        # CLEAN TEXT
        # ----------------------------------------------------

        full_text = re.sub(
            r"\n{3,}",
            "\n\n",
            full_text
        ).strip()

        # ----------------------------------------------------
        # FAST PATH
        #
        # For small/medium PDFs, use ONE QWEN REQUEST.
        # ----------------------------------------------------

        if len(full_text) <= 18000:

            prompt = f"""
You are a document summarization assistant.

Create a concise structured summary of the PDF text below.

Use exactly this structure:

## Overview

Write 2-3 sentences describing the document.

## Main Topics

Write 4-6 bullet points covering the major topics.

## Key Takeaways

Write 4-6 bullet points containing the most
important conclusions or findings.

Rules:

- Use only information explicitly present in the PDF text.
- Do not add outside knowledge.
- Do not invent facts.
- Do not make unsupported assumptions.
- Keep the summary concise.
- Do not add sections other than the requested sections.

PDF TEXT:

{full_text}

"""

            return call_colab(
                prompt,
                max_new_tokens=500,
                timeout=180
            )

        # ----------------------------------------------------
        # LONG PDF PATH
        #
        # Use larger chunks than before.
        # ----------------------------------------------------

        chunks = create_chunks(
            full_text,
            chunk_size=14000,
            overlap=500
        )

        # ----------------------------------------------------
        # LIMIT NUMBER OF CHUNKS
        #
        # This prevents extremely long PDFs from generating
        # dozens of model requests.
        # ----------------------------------------------------

        max_chunks = 4

        if len(chunks) > max_chunks:

            # Keep beginning, middle and ending portions.
            selected_chunks = []

            selected_chunks.append(
                chunks[0]
            )

            if len(chunks) >= 3:

                middle_index = len(chunks) // 2

                selected_chunks.append(
                    chunks[middle_index]
                )

            if len(chunks) >= 4:

                selected_chunks.append(
                    chunks[-2]
                )

            selected_chunks.append(
                chunks[-1]
            )

            chunks = selected_chunks

        # ----------------------------------------------------
        # INTERMEDIATE SUMMARIES
        # ----------------------------------------------------

        chunk_summaries = []

        for index, chunk in enumerate(chunks):

            prompt = f"""
You are summarizing one section of a PDF document.

Extract only the important information from this section.

Focus on:

- main concepts
- important findings
- methods
- important facts
- conclusions

Rules:

- Use only information explicitly present in the section.
- Do not add outside knowledge.
- Do not invent facts.
- Keep the summary concise.

PDF SECTION {index + 1}:

{chunk}

"""

            result = call_colab(
                prompt,
                max_new_tokens=250,
                timeout=180
            )

            if result.get("success"):

                summary = result.get(
                    "summary",
                    ""
                )

                if summary:
                    chunk_summaries.append(
                        summary
                    )

        if not chunk_summaries:

            return {
                "success": False,
                "error": (
                    "Could not generate an intermediate "
                    "summary for the PDF."
                )
            }

        # ----------------------------------------------------
        # FINAL SUMMARY
        # ----------------------------------------------------

        combined = "\n\n".join(
            chunk_summaries
        )

        final_prompt = f"""
You are a document summarization assistant.

Create a concise structured summary of the PDF
using ONLY the extracted section summaries below.

Use exactly this structure:

## Overview

Write 2-3 sentences describing the document.

## Main Topics

Write 4-6 bullet points covering the major topics.

## Key Takeaways

Write 4-6 bullet points containing the most
important conclusions or findings.

Rules:

- Use only information contained in the supplied summaries.
- Do not add outside knowledge.
- Do not invent facts.
- Do not make unsupported assumptions.
- Keep the summary concise.
- Do not add extra sections.

DOCUMENT SECTION SUMMARIES:

{combined}

"""

        return call_colab(
            final_prompt,
            max_new_tokens=500,
            timeout=180
        )

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# YOUTUBE
# ============================================================

@app.post("/summarize-youtube")
def summarize_youtube(url: str):

    try:

        from youtube_transcript_api import (
            YouTubeTranscriptApi
        )

        match = re.search(
            r"(?:v=|youtu\.be/|youtube\.com/shorts/)"
            r"([^&?/]+)",
            url
        )

        if not match:

            return {
                "success": False,
                "error": "Invalid YouTube URL."
            }

        video_id = match.group(1)

        api = YouTubeTranscriptApi()

        transcript = api.fetch(
            video_id
        )

        transcript_text = " ".join(
            item.text
            for item in transcript
        )

        if len(transcript_text.strip()) < 100:

            return {
                "success": False,
                "error": (
                    "Could not extract enough transcript "
                    "text from the video."
                )
            }

        transcript_text = transcript_text[:40000]

        prompt = f"""
You are a YouTube video summarization assistant.

Summarize the following video transcript.

Use exactly this structure:

## Overview

Write 2-3 concise sentences explaining the main topic
and purpose of the video.

## Key Points

Write 5-7 bullet points covering the most important
information discussed.

## Main Takeaways

Write 3-5 bullet points containing the most useful
conclusions from the video.

Rules:

- Use only information from the transcript.
- Do not invent information.
- Do not add outside knowledge.
- Keep the summary clear and concise.

TRANSCRIPT:

{transcript_text}

"""

        return call_colab(
            prompt,
            max_new_tokens=600,
            timeout=240
        )

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# RESEARCH PAPER
# ============================================================

@app.post("/summarize-research")
async def summarize_research(
    file: UploadFile = File(...)
):

    try:

        # ----------------------------------------------------
        # CHECK FILE
        # ----------------------------------------------------

        if not file.filename.lower().endswith(".pdf"):

            return {
                "success": False,
                "error": "Please upload a PDF file."
            }

        contents = await file.read()

        # ----------------------------------------------------
        # EXTRACT TEXT
        # ----------------------------------------------------

        full_text = extract_pdf_text(contents)

        if len(full_text.strip()) < 100:

            return {
                "success": False,
                "error": (
                    "Could not extract enough text "
                    "from the research paper."
                )
            }

        # ----------------------------------------------------
        # CLEAN TEXT
        # ----------------------------------------------------

        full_text = re.sub(
            r"\n{3,}",
            "\n\n",
            full_text
        ).strip()

        # ====================================================
        # FAST PATH
        #
        # Most normal research papers will use this path
        # if their extracted text is <= 30,000 characters.
        # ====================================================

        if len(full_text) <= 30000:

            prompt = f"""
You are an academic research paper summarization assistant.

Create a structured summary of the research paper.

Use EXACTLY this structure:

## Research Problem

State the research problem ONLY if it is explicitly
stated or clearly described in the paper.

## Objective

State the objective ONLY if explicitly stated.

## Methodology

Describe the methodology, algorithms, architecture,
experimental setup, tools, training techniques,
and inference techniques explicitly mentioned.

## Dataset / Data

Mention ONLY datasets or data sources explicitly
named in the paper.

## Key Features / Components

List the important system, model, architectural,
or technical components explicitly described.

## Results / Evaluation

Report ONLY explicit measurements, evaluation results,
comparisons, or performance values from the paper.

## Key Contributions

List ONLY contributions explicitly stated or clearly
identified by the authors.

## Conclusion

Summarize the paper's stated conclusion ONLY if
one is explicitly provided.

IMPORTANT RULES:

- Use ONLY information contained in the research paper.
- Do NOT use outside knowledge.
- Do NOT guess.
- Do NOT invent datasets.
- Do NOT invent tools.
- Do NOT invent methods.
- Do NOT invent results.
- Do NOT invent metrics.
- Do NOT invent contributions.
- Do NOT treat background information as a result.
- Preserve important numerical values exactly.
- Do NOT include a Limitations section.
- Do NOT add any section other than the requested sections.

If information for a requested section is genuinely
not available, write:

"Not explicitly stated in the paper."

RESEARCH PAPER:

{full_text}

"""

            return call_colab(
                prompt,
                max_new_tokens=850,
                timeout=240
            )

        # ====================================================
        # LONG RESEARCH PAPER
        # ====================================================

        chunks = create_chunks(
            full_text,
            chunk_size=14000,
            overlap=700
        )

        # ----------------------------------------------------
        # Limit intermediate requests
        # ----------------------------------------------------

        max_chunks = 4

        if len(chunks) > max_chunks:

            selected_chunks = []

            # Beginning
            selected_chunks.append(
                chunks[0]
            )

            # Early-middle
            if len(chunks) >= 3:

                selected_chunks.append(
                    chunks[len(chunks) // 3]
                )

            # Late-middle
            if len(chunks) >= 4:

                selected_chunks.append(
                    chunks[(2 * len(chunks)) // 3]
                )

            # End
            selected_chunks.append(
                chunks[-1]
            )

            chunks = selected_chunks

        # ----------------------------------------------------
        # INTERMEDIATE PAPER NOTES
        # ----------------------------------------------------

        notes = []

        for index, chunk in enumerate(chunks):

            prompt = f"""
You are analyzing section {index + 1}
of an academic research paper.

Extract ONLY information explicitly contained
in this section.

Focus on:

- research problem
- objective
- methodology
- datasets/data
- important features/components
- results/evaluation
- key contributions
- conclusion

Rules:

- Do not use outside knowledge.
- Do not guess.
- Do not infer missing information.
- Do not invent datasets.
- Do not invent methods.
- Do not invent tools.
- Do not invent results.
- Do not invent metrics.
- Preserve important numerical values.

PAPER SECTION:

{chunk}

"""

            result = call_colab(
                prompt,
                max_new_tokens=350,
                timeout=180
            )

            if result.get("success"):

                note = result.get(
                    "summary",
                    ""
                )

                if note:
                    notes.append(note)

        if not notes:

            return {
                "success": False,
                "error": (
                    "Could not generate research paper notes."
                )
            }

        # ----------------------------------------------------
        # COMBINE NOTES
        # ----------------------------------------------------

        combined_notes = "\n\n".join(
            notes
        )

        # ----------------------------------------------------
        # FINAL RESEARCH PAPER SUMMARY
        # ----------------------------------------------------

        final_prompt = f"""
You are an academic research paper summarization assistant.

Create a structured summary using ONLY the information
contained in the extracted paper notes below.

Use EXACTLY this structure:

## Research Problem

State the research problem ONLY if explicitly stated
or clearly described in the paper notes.

## Objective

State the objective ONLY if explicitly stated.

## Methodology

Describe the methodology, algorithms, architecture,
experimental setup, tools, training techniques,
and inference techniques explicitly mentioned.

## Dataset / Data

Mention ONLY datasets or data sources explicitly
named in the paper.

## Key Features / Components

List the important system, model, architectural,
or technical components explicitly described.

## Results / Evaluation

Report ONLY explicit measurements, evaluation results,
comparisons, or performance values from the paper.

## Key Contributions

List ONLY contributions explicitly stated or clearly
identified by the authors.

## Conclusion

Summarize the paper's stated conclusion ONLY if
one is explicitly provided.

IMPORTANT RULES:

- Use ONLY information from the supplied paper notes.
- Do NOT use outside knowledge.
- Do NOT guess or infer missing information.
- Do NOT invent datasets.
- Do NOT invent tools.
- Do NOT invent methods.
- Do NOT invent results.
- Do NOT invent metrics.
- Do NOT invent contributions.
- Do NOT treat general background information as a result.
- Do NOT turn an implication into an explicit claim.
- Preserve important numerical values exactly.
- Do NOT include a Limitations section.
- Do not add an introduction before Research Problem.
- Do not add an extra conclusion after Conclusion.
- Do not add any extra sections.

If information for a requested section is not explicitly
available in the paper notes, write:

"Not explicitly stated in the paper."

PAPER NOTES:

{combined_notes}

"""

        return call_colab(
            final_prompt,
            max_new_tokens=850,
            timeout=240
        )

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# MEETING TRANSCRIPT
# ============================================================

@app.post("/summarize-meeting")
def summarize_meeting(text: str):

    try:

        if len(text.strip()) < 50:

            return {
                "success": False,
                "error": (
                    "Please provide a longer meeting transcript."
                )
            }

        meeting_text = text[:40000]

        prompt = f"""
You are a professional meeting summarization assistant.

Summarize the following meeting transcript.

Use exactly this structure:

## Meeting Overview

Write 2-3 sentences describing the purpose and main
discussion of the meeting.

## Discussion Points

Write 4-7 bullet points covering the major topics discussed.

## Decisions Made

Write bullet points ONLY for decisions that were
actually approved, adopted, passed, withdrawn, rejected,
or otherwise explicitly decided in the transcript.

IMPORTANT:

- Carefully distinguish between a motion being proposed
  and a motion actually being approved.
- If a vote fails, do NOT describe that proposal as approved.
- If an amendment passes but the main motion later fails,
  report the amendment and the failed main motion separately.
- Preserve explicit vote results when important.
- Do not treat discussion of a proposal as a decision.

## Action Items

Write bullet points describing tasks that were explicitly
assigned or required.

Include:

- what needs to be done
- who is responsible, if explicitly mentioned
- deadline, if explicitly mentioned

Do not treat general announcements as action items unless
someone is explicitly required to perform an action.

## Important Follow-ups

Write bullet points for:

- scheduled future meetings
- upcoming events
- unresolved matters
- items requiring future discussion
- other explicitly stated follow-ups

Rules:

- Use ONLY information from the transcript.
- Do not invent decisions.
- Do not assign responsibilities unless explicitly stated.
- Do not invent deadlines.
- Do not infer that a proposal passed merely because it
  was discussed.
- Do not confuse an amendment vote with the final motion vote.
- Preserve explicit vote outcomes.

If there are no decisions, write:

"None explicitly mentioned."

If there are no action items, write:

"None explicitly mentioned."

If there are no important follow-ups, write:

"None explicitly mentioned."

MEETING TRANSCRIPT:

{meeting_text}

"""

        return call_colab(
            prompt,
            max_new_tokens=700,
            timeout=240
        )

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }