import math
import re
from collections import Counter

STOPWORDS = {
    "the", "a", "an", "is", "are", "of", "for", "to", "and", "or", "in", "on",
    "what", "which", "how", "do", "does", "i", "my", "me", "it", "this", "that",
    "be", "can", "with", "at", "by", "from", "about", "tell", "give",
}


def tokenize(text):
    words = re.findall(r"[a-z0-9₹]+", text.lower())
    return [w for w in words if w not in STOPWORDS and len(w) > 1]


class SearchIndex:
    def __init__(self, records):
        self.records = records
        # Title is repeated so that title matches count more than body matches.
        self.docs = [tokenize(f"{r.title} {r.title} {r.text}") for r in records]
        self.n = len(self.docs)
        self.avg_len = sum(len(d) for d in self.docs) / max(self.n, 1)
        self.df = Counter()
        for doc in self.docs:
            self.df.update(set(doc))

    def search(self, query, top_k=5):
        q_terms = tokenize(query)
        k1, b = 1.5, 0.75
        scored = []
        for idx, doc in enumerate(self.docs):
            tf = Counter(doc)
            score = 0.0
            for term in q_terms:
                if term not in tf:
                    continue
                idf = math.log(1 + (self.n - self.df[term] + 0.5) / (self.df[term] + 0.5))
                denom = tf[term] + k1 * (1 - b + b * len(doc) / self.avg_len)
                score += idf * tf[term] * (k1 + 1) / denom
            if score > 0:
                scored.append((round(score, 3), self.records[idx]))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return scored[:top_k]