import pandas as pd
import re

# Load your dataset
df = pd.read_csv("extracted_profiles.csv")  # Replace with your actual file path

# Function to parse profile text into structured fields
def parse_profile(text):
    # Clean up common encoding artifacts
    text = text.replace("â€“", "-").replace("Â", "").replace("â€™", "'")

    # Extract name using a robust pattern
    name_match = re.search(r"Profile\s*[-–—]?\s*(.+)", text, re.IGNORECASE)
    name = name_match.group(1).strip() if name_match else None

    # Define sections to extract
    sections = {
        "Background": None,
        "Executive Summary": None,
        "Tool Exposure": None,
        "Representative Experience": None
    }

    # Split text into lines and initialize section tracking
    lines = text.splitlines()
    current_section = None
    section_text = {key: [] for key in sections}

    for line in lines:
        line = line.strip()
        if not line:
            continue
        for key in sections:
            if line.startswith(key):
                current_section = key
                break
        else:
            if current_section:
                section_text[current_section].append(line)

    # Join lines for each section
    for key in sections:
        sections[key] = " ".join(section_text[key]) if section_text[key] else None

    return {
        "Name": name,
        "Background": sections["Background"],
        "Executive Summary": sections["Executive Summary"],
        "Tool Exposure": sections["Tool Exposure"],
        "Representative Experience": sections["Representative Experience"]
    }

# Apply the parser to the DataFrame
structured_df = df["Profile Text"].apply(parse_profile).apply(pd.Series)

# Combine with slide number for reference
final_df = pd.concat([df["Slide Number"], structured_df], axis=1)

# Save to CSV
final_df.to_csv("structured_candidate_profiles.csv", index=False, encoding="utf-8")

print("Structured profile data saved to 'structured_candidate_profiles.csv'.")
