import PyPDF2
import docx
import re
import math
from collections import Counter

STOP_WORDS = set([
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are", "aren't", "as", "at", 
    "be", "because", "been", "before", "being", "below", "between", "both", "but", "by", "can't", "cannot", "could", 
    "couldn't", "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during", "each", "few", "for", 
    "from", "further", "had", "hadn't", "has", "hasn't", "have", "haven't", "having", "he", "he'd", "he'll", "he's", 
    "her", "here", "here's", "hers", "herself", "him", "himself", "his", "how", "how's", "i", "i'd", "i'll", "i'm", 
    "i've", "if", "in", "into", "is", "isn't", "it", "it's", "its", "itself", "let's", "me", "more", "most", "mustn't", 
    "my", "myself", "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other", "ought", "our", "ours", 
    "ourselves", "out", "over", "own", "same", "shan't", "she", "she'd", "she'll", "she's", "should", "shouldn't", 
    "so", "some", "such", "than", "that", "that's", "the", "their", "theirs", "them", "themselves", "then", "there", 
    "there's", "these", "they", "they'd", "they'll", "they're", "they've", "this", "those", "through", "to", "too", 
    "under", "until", "up", "very", "was", "wasn't", "we", "we'd", "we'll", "we're", "we've", "were", "weren't", 
    "what", "what's", "when", "when's", "where", "where's", "which", "while", "who", "who's", "whom", "why", 
    "why's", "with", "won't", "would", "wouldn't", "you", "you'd", "you'll", "you're", "you've", "your", "yours", 
    "yourself", "yourselves"
])

def extract_text_from_pdf(file_stream):
    text = ""
    reader = PyPDF2.PdfReader(file_stream)
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

def extract_text_from_docx(file_stream):
    doc = docx.Document(file_stream)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text

def extract_text(file_stream, filename):
    if filename.lower().endswith('.pdf'):
        return extract_text_from_pdf(file_stream)
    elif filename.lower().endswith('.docx'):
        return extract_text_from_docx(file_stream)
    else:
        return file_stream.read().decode('utf-8', errors='ignore')

def get_words(text):
    text = text.lower()
    words = re.findall(r'\b[a-z]{3,}\b', text)
    return [w for w in words if w not in STOP_WORDS]

def calculate_cosine_similarity(text1, text2):
    words1 = get_words(text1)
    words2 = get_words(text2)
    
    if not words1 or not words2:
        return 0.0

    count1 = Counter(words1)
    count2 = Counter(words2)
    
    words_set = set(count1.keys()).union(set(count2.keys()))
    
    dot_product = sum(count1.get(k, 0) * count2.get(k, 0) for k in words_set)
    mag1 = math.sqrt(sum(count1.get(k, 0)**2 for k in words_set))
    mag2 = math.sqrt(sum(count2.get(k, 0)**2 for k in words_set))
    
    if mag1 == 0 or mag2 == 0:
        return 0.0
    return dot_product / (mag1 * mag2)

def clean_and_extract_keywords(text):
    words = get_words(text)
    # Simple top words as keywords
    counts = Counter(words)
    # Return top 30 words as keywords
    return set([word for word, count in counts.most_common(30)])

def analyze_resume(resume_text, job_description):
    """
    Analyzes the resume text against the job description.
    Returns: score (0-100), matched_keywords, missing_keywords, suggestions
    """
    if not resume_text or not job_description:
        return 0.0, [], [], ["Could not extract text from document or JD is empty."]

    # 1. Calculate basic Cosine Similarity Score using bag of words
    similarity = calculate_cosine_similarity(job_description, resume_text)
    score = min(round(similarity * 150, 2), 100.0) # Scale it up slightly as BoW is strict

    # 2. Extract Keywords
    jd_keywords = clean_and_extract_keywords(job_description)
    resume_keywords = set(get_words(resume_text)) # Check against all resume words

    # 3. Compare Keywords
    matched_keywords = list(jd_keywords.intersection(resume_keywords))
    missing_keywords = list(jd_keywords.difference(resume_keywords))
    
    matched_keywords.sort()
    missing_keywords.sort()

    suggestions = []
    if score < 40:
        suggestions.append("Your resume does not align well with the job description. Consider a major rewrite to target the role.")
    elif score < 70:
        suggestions.append("Your resume is okay, but lacks some key terms. Try incorporating more relevant keywords.")
    else:
        suggestions.append("Great match! Just fine-tune the missing keywords if possible.")

    if missing_keywords:
        suggestions.append(f"Try adding these skills/keywords if you have them: {', '.join(missing_keywords[:5])}.")

    return score, matched_keywords, missing_keywords, suggestions
