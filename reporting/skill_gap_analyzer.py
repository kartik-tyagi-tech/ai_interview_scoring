def classify_gap(score, dimension):

    if score >= 4:
        if dimension == "confidence":
            return "Strong Performance – Confident speaking style."
        return "Strong Performance"

    elif score >= 3:
        if dimension == "clarity":
            return "Medium Gap – Improve answer structure (definition → explanation → example)."
        elif dimension == "fluency":
            return "Medium Gap – Improve speaking pace and reduce hesitation."
        elif dimension == "relevance":
            return "Medium Gap – Stay more focused on the question."
        elif dimension == "confidence":
            return "Medium Gap – Improve voice projection and speaking confidence."
        else:
            return "Medium Gap – Needs improvement."

    else:
        if dimension == "clarity":
            return "High Gap – Answers lack structured explanation."
        elif dimension == "fluency":
            return "High Gap – Speech confidence and flow need improvement."
        elif dimension == "relevance":
            return "High Gap – Answers are not sufficiently aligned with the question."
        elif dimension == "confidence":
            return "High Gap – Low confidence detected in speech delivery."
        else:
            return "High Gap – Significant improvement needed."