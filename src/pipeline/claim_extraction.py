from __future__ import annotations

import re
from dataclasses import dataclass

from src.core.schemas import AnswerInput, Claim


@dataclass
class ExtractedClaim:
    text: str
    start: int
    end: int
    claim_type: str = "factual"


class ClaimExtractor:
    SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")
    NUMBER_PATTERN = re.compile(r"\b\d+(?:[.,]\d+)*(?:%| percent)?\b")
    DATE_PATTERN = re.compile(
        r"\b(?:\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{4}[-/]\d{1,2}[-/]\d{1,2}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4})\b",
        re.IGNORECASE,
    )
    ENTITY_PATTERN = re.compile(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b")

    def __init__(self, min_claim_length: int = 10, max_claim_length: int = 500):
        self.min_claim_length = min_claim_length
        self.max_claim_length = max_claim_length

    def extract(self, answer_input: AnswerInput) -> list[Claim]:
        claims = []
        text = answer_input.answer
        sentences = self._split_sentences(text)

        claim_id = 0
        for sent_text, sent_start, sent_end in sentences:
            extracted = self._extract_from_sentence(sent_text, text, sent_start)
            for ext in extracted:
                if self.min_claim_length <= len(ext.text) <= self.max_claim_length:
                    claim = Claim(
                        id=f"claim_{claim_id}",
                        text=ext.text,
                        source_span=(ext.start, ext.end),
                        claim_type=ext.claim_type,
                    )
                    claims.append(claim)
                    claim_id += 1

        return claims

    def _split_sentences(self, text: str) -> list[tuple[str, int, int]]:
        sentences = []
        last_end = 0
        for match in self.SENTENCE_SPLIT.finditer(text):
            raw_text = text[last_end : match.start()]
            sent_text = raw_text.strip()
            if sent_text:
                leading_whitespace = len(raw_text) - len(raw_text.lstrip())
                start = last_end + leading_whitespace
                sentences.append((sent_text, start, start + len(sent_text)))
            last_end = match.end()
        if last_end < len(text):
            raw_text = text[last_end:]
            sent_text = raw_text.strip()
            if sent_text:
                leading_whitespace = len(raw_text) - len(raw_text.lstrip())
                start = last_end + leading_whitespace
                sentences.append((sent_text, start, start + len(sent_text)))
        return sentences

    def _extract_from_sentence(
        self, sent_text: str, full_text: str, sent_start: int = 0
    ) -> list[ExtractedClaim]:
        claims = []
        has_numbers = bool(self.NUMBER_PATTERN.search(sent_text))
        has_dates = bool(self.DATE_PATTERN.search(sent_text))
        has_entities = len(self.ENTITY_PATTERN.findall(sent_text)) >= 2

        if has_numbers or has_dates or has_entities:
            claims.append(
                ExtractedClaim(
                    text=sent_text,
                    start=sent_start,
                    end=sent_start + len(sent_text),
                    claim_type="factual",
                )
            )
        elif len(sent_text) > self.min_claim_length:
            claims.append(
                ExtractedClaim(
                    text=sent_text,
                    start=sent_start,
                    end=sent_start + len(sent_text),
                    claim_type="assertion",
                )
            )

        return claims


def extract_claims(answer_input: AnswerInput) -> list[Claim]:
    extractor = ClaimExtractor()
    return extractor.extract(answer_input)
