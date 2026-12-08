import streamlit as st
from google import genai
from pydantic import BaseModel

# Initialize the Gemini client (automatically picks up GEMINI_API_KEY from environment)
client = genai.Client()

# Define the exact structure we want from the AI analysis
class FeedbackAnalysis(BaseModel):
    sentiment: str
    emotion: str
    suggested_solution: str

# Page setup
st.set_page_config(page_title="Customer Feedback Analyzer", page_icon="💬")
st.title("Customer Feedback Analyzer & Response Generator")

# Initialize session state to remember results across button clicks
if "analysis" not in st.session_state:
    st.session_state.analysis = None
if "email_draft" not in st.session_state:
    st.session_state.email_draft = ""

# 1. Customer feedback input box
feedback_input = st.text_area(
    "Customer Feedback", 
    placeholder="Paste customer review, support ticket, or complaint here...",
    height=150
)

# 2. Analyze Sentiment button
if st.button("Analyze Sentiment", type="primary"):
    if feedback_input.strip():
        with st.spinner("Analyzing feedback..."):
            prompt = f"""
            Analyze the following customer feedback:
            "{feedback_input}"
            
            Provide:
            1. Overall sentiment (Positive, Neutral, or Negative).
            2. The primary emotion detected (e.g., Frustrated, Delighted, Confused, Angry).
            3. A concise, actionable suggested solution for the support team.
            """
            
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": FeedbackAnalysis,
                },
            )
            
            # Save the parsed result into session state
            st.session_state.analysis = response.parsed
            st.session_state.email_draft = "" # Reset previous email if new analysis runs
    else:
        st.warning("Please enter some customer feedback first.")

# Display Analysis Results if available
if st.session_state.analysis:
    st.divider()
    col1, col2 = st.columns(2)
    
    # 3. Sentiment result
    with col1:
        st.subheader("Sentiment Result")
        st.info(st.session_state.analysis.sentiment)
        
    # 4. Emotion identification
    with col2:
        st.subheader("Emotion Identification")
        st.warning(st.session_state.analysis.emotion)
        
    # 5. Suggested solution
    st.subheader("Suggested Solution")
    st.success(st.session_state.analysis.suggested_solution)
    
    st.divider()
    
    # 6. Generate Email button
    if st.button("Generate Email"):
        with st.spinner("Drafting professional response..."):
            email_prompt = f"""
            Write a polite, empathetic, and professional customer support email responding to this feedback:
            Feedback: "{feedback_input}"
            
            Context from analysis:
            - Customer Emotion: {st.session_state.analysis.emotion}
            - Proposed Solution to offer: {st.session_state.analysis.suggested_solution}
            
            Include a clear Subject line and placeholders like [Customer Name] and [Your Name].
            """
            
            email_response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=email_prompt
            )
            st.session_state.email_draft = email_response.text

# 7. Generated professional email
if st.session_state.email_draft:
    st.subheader("Generated Professional Email")
    st.text_area("Email Draft (Ready to copy)", value=st.session_state.email_draft, height=250)