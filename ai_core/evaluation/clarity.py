import language_tool_python

tool = language_tool_python.LanguageTool('en-US')

def compute_grammar_score(text):
    if not text.strip():
        return 0.0

    matches = tool.check(text)
    error_count = len(matches)
    word_count = len(text.split())

    if word_count == 0:
        return 0.0

    error_ratio = error_count / word_count

    # Convert to 1–5 scale
    score = max(0, 5 * (1 - error_ratio))

    return float(score)

def compute_lexical_metrics(text):
    if not text.strip():
        return 0.0, 0.0, 0.0

    words = text.split()
    word_count = len(words)
    
    if word_count == 0:
        return 0.0, 0.0, 0.0
        
    # Lexical Diversity (TTR): Ratio of Unique Words
    unique_words = len(set([w.lower() for w in words]))
    ttr = unique_words / word_count
    
    # Average Sentence Length (ASL): Word count vs terminal punctuation
    sentences = max(1, text.count('.') + text.count('?') + text.count('!'))
    asl = word_count / sentences

    return float(ttr), float(asl), float(word_count)