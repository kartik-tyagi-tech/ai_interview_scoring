def extract_fluency_features(text):
    text = text.lower()
    words = text.split()

    fillers = ["um", "uh", "maybe", "i think", "not sure"]

    return [
        len(words),                               # word count
        text.count(".") + 1,                      # sentence count
        sum(text.count(f) for f in fillers),      # filler count
        len(set(words)) / max(len(words), 1),     # lexical diversity
    ]
