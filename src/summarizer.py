import re
from heapq import nlargest

from transformers import pipeline


class SummarizationEngine:
    def __init__(self, model_name: str):
        self.model_name = model_name
        self._summarizer = None

    def _get_summarizer(self):
        if self._summarizer is None:
            self._summarizer = pipeline(
                "summarization",
                model=self.model_name,
                tokenizer=self.model_name,
                device=-1,
            )
        return self._summarizer

    def summarize(self, text: str, detailed: bool = False) -> str:
        try:
            return self._transformer_summary(text, detailed=detailed)
        except (ImportError, OSError, RuntimeError, ValueError):
            return self._extractive_summary(text, detailed=detailed)

    def _transformer_summary(self, text: str, detailed: bool) -> str:
        summarizer = self._get_summarizer()
        chunks = _split_text(text)
        partial_summaries = []
        for chunk in chunks:
            word_count = len(chunk.split())
            if word_count < 35:
                partial_summaries.append(chunk)
                continue

            max_length = _summary_max_length(word_count, detailed)
            min_length = max(25, round(max_length * 0.6))
            result = summarizer(
                chunk,
                max_length=max_length,
                min_length=min(min_length, max_length - 1),
                do_sample=False,
                truncation=True,
            )
            partial_summaries.append(result[0]["summary_text"])

        return "\n\n".join(summary.strip() for summary in partial_summaries if summary.strip())

    def _extractive_summary(self, text: str, detailed: bool) -> str:
        sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if part.strip()]
        if len(sentences) <= 2:
            return " ".join(sentences)

        words = re.findall(r"[a-zA-Z][a-zA-Z'-]+", text.lower())
        stop_words = _stop_words()
        frequencies = {}
        for word in words:
            if word not in stop_words:
                frequencies[word] = frequencies.get(word, 0) + 1

        if not frequencies:
            return " ".join(sentences)

        highest = max(frequencies.values())
        for word, frequency in frequencies.items():
            frequencies[word] = frequency / highest

        scores = {}
        for index, sentence in enumerate(sentences):
            sentence_words = re.findall(r"[a-zA-Z][a-zA-Z'-]+", sentence.lower())
            score = sum(frequencies.get(word, 0) for word in sentence_words)
            scores[index] = score / max(1, len(sentence_words))

        count = max(2, round(len(sentences) * (0.4 if detailed else 0.25)))
        count = min(count, len(sentences))
        selected = sorted(nlargest(count, scores, key=scores.get))
        return " ".join(sentences[index] for index in selected)


def _summary_max_length(word_count: int, detailed: bool) -> int:
    ratio = 0.45 if detailed else 0.32
    minimum = 60 if detailed else 45
    maximum = 180 if detailed else 135
    return min(maximum, max(minimum, round(word_count * ratio)))


def _split_text(text: str, target_words: int = 350) -> list[str]:
    chunks = []
    current_sentences = []
    current_word_count = 0

    def flush() -> None:
        nonlocal current_word_count
        if current_sentences:
            chunks.append(" ".join(current_sentences))
            current_sentences.clear()
        current_word_count = 0

    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    for sentence in sentences:
        words = sentence.split()
        if not words:
            continue

        if len(words) > target_words:
            flush()
            chunks.extend(
                " ".join(words[start:start + target_words])
                for start in range(0, len(words), target_words)
            )
        elif current_word_count + len(words) > target_words:
            flush()
            current_sentences.append(sentence)
            current_word_count = len(words)
        else:
            current_sentences.append(sentence)
            current_word_count += len(words)

    flush()
    return chunks


def _stop_words() -> set[str]:
    return {
        "a", "an", "and", "are", "as", "at", "be", "been", "but", "by",
        "for", "from", "has", "had", "he", "her", "his", "i", "in", "is",
        "it", "its", "of", "on", "or", "that", "the", "their", "them",
        "there", "this", "to", "was", "we", "were", "which", "with", "you",
    }
