from pptx import Presentation
import pandas as pd

def extract_candidate_profiles(pptx_path):
    # Load the presentation
    prs = Presentation(pptx_path)

    # List to hold candidate profiles
    candidates = []

    # Iterate through each slide
    for i, slide in enumerate(prs.slides):
        slide_text = []
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                slide_text.append(shape.text.strip())
        full_text = "\n".join(slide_text).strip()
        candidates.append({
            "Slide Number": i + 1,
            "Profile Text": full_text
        })

    return pd.DataFrame(candidates)

# Example usage
if __name__ == "__main__":
    pptx_file = "AllCVs.pptx"  # Replace with your actual file path
    try:
        df_profiles = extract_candidate_profiles(pptx_file)
        print(df_profiles)
        # Optionally save to CSV
        df_profiles.to_csv("extracted_profiles.csv", index=False)
        print("Profiles saved to extracted_profiles.csv")
    except Exception as e:
        print(f"Error: {e}")
