import re
import streamlit as st
from SpacyVer2 import process_query, education_variants

st.title("🔍 Welcome to GenAI: CV Screening")
st.subheader("📋 Describe the job requirement below")

# 👉 Skill and level input
skill_input = st.text_input("🔧 Enter specific skill (e.g., Python)", key="Skill")
skill_level_input = st.selectbox("📊 Required skill proficiency level", ["Beginner", "Intermediate", "Expert"], index=1)

# 📝 Job requirement query
candidature_info = st.text_area("📌 Provide the information for the required Candidature")

# 🔘 Button to trigger matching
if st.button("Process Input"):
    if candidature_info:
        # Pass skill and proficiency level to query processor
        results, keywords = process_query(candidature_info, skill=skill_input, skill_level=skill_level_input)

        st.subheader("🎯 Matched Keywords")
        st.markdown(", ".join([f"**:green[{kw}]**" for kw in keywords]))

        st.subheader("🧑‍💼 Candidate List")
        for candidate in results:
            with st.expander(candidate["Name"]):
                def highlight(text, keywords):
                    expanded_keywords = set()
                    for kw in keywords:
                        expanded_keywords.update(education_variants.get(kw, {kw}))

                    sorted_keywords = sorted(expanded_keywords, key=len, reverse=True)
                    for kw in sorted_keywords:
                        if re.search(r'\W', kw):
                            pattern = re.compile(re.escape(kw), re.IGNORECASE)
                            text = pattern.sub(
                                lambda m: f'<span style="color:blue"><b>{m.group(0)}</b></span>',
                                text
                            )
                        else:
                            pattern = re.compile(rf'\b({re.escape(kw)})\b', re.IGNORECASE)
                            text = pattern.sub(
                                r'<span style="color:blue"><b>\1</b></span>',
                                text
                            )
                    return text

                st.markdown(f"""
                **✅ Score:** {candidate['Score']}  
                **📚 Background:**  
                {highlight(candidate['Background'], keywords)}

                **📝 Executive Summary:**  
                {highlight(candidate['Executive Summary'], keywords)}  

                **💼 Experience:**  
                {highlight(candidate['Representative Experience'], keywords)}  

                **🛠️ Tools:**  
                {highlight(candidate['Tool Exposure'], keywords)}  
                """, unsafe_allow_html=True)
    else:
        st.warning("⚠️ Please enter job description before processing.")

# (Optional legacy UI elements, if needed later)
# st.subheader("OR")
# st.subheader("Select from dropdown below")
# Experience = st.slider('Experience in Years', 0, 45)
# Education = st.selectbox('Education Level', ('Bachelor of Engineering', 'MTech', 'BTech/B.Tech'))
# Industry = st.selectbox('Industry', ('Automotive', 'Pharmacy', 'Financial'))
# if st.button('Submit Dropdown Info'):
#     st.write("Experience:", Experience)
#     st.write("Education:", Education)
#     st.write("Industry:", Industry)