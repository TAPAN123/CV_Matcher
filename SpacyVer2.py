import pandas as pd
import spacy
import re
from spacy.matcher import PhraseMatcher

# Load spaCy modelpychar
nlp = spacy.load("en_core_web_sm")

# Education variants mapping for bidirectional matching
education_variants = {
    "btech": {"btech", "bachelor of technology", "bachelor of engineering"},
    "bachelor of technology": {"btech", "bachelor of technology", "bachelor of engineering"},
    "bachelor of engineering": {"btech", "bachelor of technology", "bachelor of engineering"},
    "mtech": {"mtech", "master of technology", "master of engineering"},
    "master of technology": {"mtech", "master of technology", "master of engineering"},
    "master of engineering": {"mtech", "master of technology", "master of engineering"}
}

tech_terms = [
    "CAN", "C", "C++"
]

# CSV file path
csv_file = "structured_candidate_profiles.csv"

def process_query(query: str, skill=None, skill_level=None):
    query = query.lower()
    doc = nlp(query)
    keywords = set()

    # PhraseMatcher setup
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    all_education_terms = set()
    for variants in education_variants.values():
        all_education_terms.update(variants)

    matcher.add("EDUCATION", [nlp.make_doc(term) for term in all_education_terms])
    matcher.add("TECH_TERMS", [nlp.make_doc(term) for term in tech_terms])
    matches = matcher(doc)
    for match_id, start, end in matches:
        span = doc[start:end]
        keywords.add(span.text.lower())

    for chunk in doc.noun_chunks:
        if not any(token.is_stop for token in chunk):
            keywords.add(" ".join(token.lemma_.lower() for token in chunk))

    for ent in doc.ents:
        keywords.add(ent.text.lower())

    for token in doc:
        if not token.is_stop and (token.pos_ in {"PROPN", "NOUN"} or token.is_alpha or token.text.isupper()):
            keywords.add(token.text.lower())

    custom_stopwords = {"need", "knowledge", "requirement", "candidate", "candidates", "person", "name", "want", "know", "names", "experience", "background"}
    final_keywords = {kw for kw in keywords if kw not in custom_stopwords}

    # Include skill and level explicitly
    if skill:
        final_keywords.add(skill.lower())
    if skill_level:
        final_keywords.add(skill_level.lower())  # Optionally incorporate logic later

    # Load candidate data
    df = pd.read_csv(csv_file).fillna("")

    def score_candidate(row):
        score = 0
        candidate_text = " ".join([
            str(row.get('Executive Summary', '')).lower(),
            str(row.get('Tool Exposure', '')).lower(),
            str(row.get('Representative Experience', '')).lower(),
            str(row.get('Background', '')).lower()
        ])

        for keyword in final_keywords:
            variants = education_variants.get(keyword, {keyword})
            for variant in variants:
                pattern = re.compile(re.escape(variant), re.IGNORECASE) if re.search(r'\W', variant) else re.compile(rf'\b{re.escape(variant)}\b', re.IGNORECASE)
                if pattern.search(candidate_text):
                    score += 1
                    break

        return score

    df['Score'] = df.apply(score_candidate, axis=1)
    df_sorted = df.sort_values(by='Score', ascending=False)
    df_filtered = df_sorted[df_sorted['Score'] >= 1]

    results = []
    for _, row in df_filtered.iterrows():
        results.append({
            "Name": row.get("Name", ""),
            "Score": row.get("Score", 0),
            "Background": row.get("Background", ""),
            "Executive Summary": row.get("Executive Summary", ""),
            "Representative Experience": row.get("Representative Experience", ""),
            "Tool Exposure": row.get("Tool Exposure", "")
        })

    return results, sorted(final_keywords)
