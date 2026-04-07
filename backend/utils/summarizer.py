import re

def detect_name(text):
    """Detect patient name using regex patterns."""
    patterns = [
        r"(?:name|patient name|patient)\s*[:\-]\s*([a-zA-Z\s\.]+)",
        r"(?:Mr\.|Ms\.|Mrs\.)\s*([a-zA-Z\s\.]+)"
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            # Clean name and take only the first line/segment
            name = match.group(1).strip().split('\n')[0]
            if len(name) > 3: # Avoid very short false positives
                return name
    return "Name not detected"

def summarize_text(text):
    if text == "Unable to read report clearly" or not text:
        return """Patient Name: Not detected
Report Type: Unknown
Summary: Could not extract medical data. Please ensure the file is clear and readable.
Condition: Unknown
Recommended Food: N/A
Avoid Food: N/A"""
    
    name = detect_name(text)
    text_lower = text.lower()

    report_type = "General Health Report"
    condition = "Good ✅"
    summary = "Your vital indicators look stable and healthy. Keep up the good work."
    food_good = "Balanced diet, fruits, and vegetables."
    food_avoid = "Processed foods, junk food, and excessive sugar."

    # Specific analysis logic
    if "hemoglobin" in text_lower or "hgb" in text_lower:
        report_type = "Blood Test (CBC)"
        if any(term in text_lower for term in ["low", "less", "anemia"]):
            condition = "Moderate ⚠️"
            summary = "Your hemoglobin is low. This may cause weakness or low energy."
            food_good = "Spinach, beetroot, pomegranate, and iron-rich foods."
            food_avoid = "Junk food, cold drinks, and caffeine with meals."
        else:
            summary = "Hemoglobin levels are in the normal range."

    elif "glucose" in text_lower or "sugar" in text_lower:
        report_type = "Diabetes Report"
        if any(term in text_lower for term in ["high", "elevated", "diabetic"]):
            condition = "Needs Attention ❌"
            summary = "Sugar level is high. Strict diet and management needed."
            food_good = "Oats, green vegetables, and high-fiber foods."
            food_avoid = "Sweets, white rice, bakery items, and sugary drinks."
        elif any(term in text_lower for term in ["pre-diabetic", "borderline"]):
            condition = "Moderate ⚠️"
            summary = "Sugar is slightly high (borderline). Be careful with your diet."
            food_good = "Whole grains, leafy greens, and regular exercise."
            food_avoid = "Excessive sugar, white bread, and fried snacks."
        else:
            summary = "Sugar levels are within normal limits."

    elif "cholesterol" in text_lower or "lipid" in text_lower:
        report_type = "Cholesterol Report"
        if any(term in text_lower for term in ["high", "elevated"]):
            condition = "Moderate ⚠️"
            summary = "Cholesterol is high. Improve your diet for heart health."
            food_good = "Fruits, nuts (almonds/walnuts), and oats."
            food_avoid = "Fried food, oily food, red meat, and butter."
        else:
            summary = "Cholesterol levels are in the healthy range."

    return f"""Patient Name: {name}
Report Type: {report_type}
Summary: {summary}
Condition: {condition}
Recommended Food: {food_good}
Avoid Food: {food_avoid}"""
