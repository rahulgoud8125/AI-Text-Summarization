from transformers import pipeline
import textstat

summarizer = pipeline(
    "summarization",
    model="sshleifer/distilbart-cnn-12-6"
)

def chunk_text(text, max_words=250, overlap=40):
    words = text.split()
    if len(words) <= max_words:
        return [text]
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + max_words, len(words))
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start = end - overlap
        if start < 0:
            start = 0
    return chunks

def summarize_article(article_text, max_chunk_words=250):
    article_text = article_text.strip()
    if not article_text:
        return "", 0, 0.0
    chunks = chunk_text(article_text, max_words=max_chunk_words)
    partial_summaries = []
    for chunk in chunks:
        summary_output = summarizer(
            chunk,
            max_length=80,
            min_length=25,
            do_sample=False
        )
        partial_summary = summary_output[0]["summary_text"]
        partial_summaries.append(partial_summary)
    final_summary = " ".join(partial_summaries).strip()
    word_count = len(final_summary.split())
    readability_score = textstat.flesch_reading_ease(final_summary)
    return final_summary, word_count, readability_score
