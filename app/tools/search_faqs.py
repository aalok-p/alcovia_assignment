from app.data import dataset
from app.errors import invalid_request

definition = {
    "name": "search_faqs",
    "description": (
        "Search programme FAQs and return the entries that answer the query, best match "
        "first. Only current answers are returned; where two entries cover the same "
        "question, the most recently updated one wins. Internal-only entries are "
        "returned to coaches only."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "What the caller wants to know, in plain words."
            }
        },
        "required": ["query"]
    }
}

RELEVANCE_RATIO = 0.4
STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "do", "does", "did", "have", "has", "had", "i", "we", "you", "my", "our",
    "your", "me", "us", "of", "to", "in", "on", "at", "for", "from", "by",
    "with", "and", "or", "if", "can", "could", "should", "would", "what",
    "when", "where", "who", "which", "why", "how", "about", "this", "that",
    "these", "those", "it", "its", "there", "as", "not", "no", "yes", "so",
    "but", "please", "tell", "get", "got", "much", "many"
}

def stem(word):
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and word.endswith("sses"):
        return word[:-2]
    if len(word) > 5 and word.endswith("ing"):
        return word[:-3]
    if len(word) > 4 and word.endswith("ed"):
        return word[:-1] if word[-3] == "e" else word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word

def tokens(text):
    words = []
    for raw in text.lower().split():
        word = "".join(ch for ch in raw if ch.isalnum())
        if word and word not in STOPWORDS:
            words.append(stem(word))
    return words

def phrase(text):
    return " ".join("".join(ch if ch.isalnum() else " " for ch in text.lower()).split())

def matches(token, words):
    return any(
        token == word or (
            len(token) >= 4 and len(word) >= 4
            and (token.startswith(word) or word.startswith(token))
        )
        for word in words
    )

def current_faqs(faqs):
    latest = {}
    for faq in faqs:
        key = phrase(faq["question"])
        kept = latest.get(key)
        if kept is None or faq["updated_at"] > kept["updated_at"]:
            latest[key] = faq
    return list(latest.values())

def run(caller_id, role, args):
    query = args.get("query")
    if not isinstance(query, str) or not query.strip():
        raise invalid_request("query must be a non-empty string.")

    query_tokens = list(dict.fromkeys(tokens(query)))
    query_phrase = phrase(query)

    hits = []
    for faq in current_faqs(dataset()["faqs"]):
        if faq.get("audience") == "internal" and role != "coach":
            continue
        question_tokens = tokens(faq["question"])
        answer_tokens = tokens(faq["answer"])
        question_hits = sum(1 for t in query_tokens if matches(t, question_tokens))
        answer_hits = sum(1 for t in query_tokens if matches(t, answer_tokens))
        if question_hits == 0 and answer_hits == 0:
            continue
        question_phrase = phrase(faq["question"])
        phrase_hit = 5 if query_phrase and (
            query_phrase in question_phrase or question_phrase in query_phrase
        ) else 0
        score = 3 * question_hits + answer_hits + phrase_hit
        if score > 0:
            hits.append((score, faq))

    if not hits:
        return {"results": []}

    top_score = max(score for score, _ in hits)
    cutoff = max(1, top_score * RELEVANCE_RATIO)
    scored = [hit for hit in hits if hit[0] >= cutoff]
    scored.sort(key=lambda item: item[1]["faq_id"])
    scored.sort(key=lambda item: item[1]["updated_at"], reverse=True)
    scored.sort(key=lambda item: item[0], reverse=True)

    return {
        "results": [
            {
                "faq_id": faq["faq_id"],
                "question": faq["question"],
                "answer": faq["answer"],
                "updated_at": faq["updated_at"]
            }
            for _, faq in scored
        ]
    }
