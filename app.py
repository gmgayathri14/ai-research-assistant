import os
import streamlit as st
import requests
from bs4 import BeautifulSoup
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("GOOGLE_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)
MODEL = "gemini-3.5-flash-lite"

def llm(prompt):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def search_agent(topic):
    url = "https://html.duckduckgo.com/html/"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.post(url, data={"q": topic}, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")
    results = []
    for r in soup.select(".result")[:5]:
        title = r.select_one(".result__a")
        snippet = r.select_one(".result__snippet")
        if title and snippet:
            results.append(f"Title: {title.text}\nSource: {title['href']}\nInfo: {snippet.text}")
    return "\n\n".join(results) if results else "No search results found"

def summarizer_agent(topic, search_results):
    return llm(f"Summarize these findings about {topic} in bullet points:\n{search_results}")

def report_agent(topic, summary, search_results):
    return llm(f"""Create a structured Markdown research report.
Topic: {topic}
Summary: {summary}
Format: # Research Report, ## Introduction, ## Key Findings, ## Detailed Analysis, ## Advantages and Limitations, ## Conclusion, ## References
Add reference links from: {search_results}""")

st.title("AI Research Assistant")
st.write("Multi-Agent System: Search -> Summarize -> Report")

topic = st.text_input("Research Topic", placeholder="Example: Impact of AI in Healthcare")

if st.button("Generate Research Report"):
    if topic:
        with st.spinner("Agents working..."):
            search_results = search_agent(topic)
            summary = summarizer_agent(topic, search_results)
            report = report_agent(topic, summary, search_results)
        tab1, tab2, tab3 = st.tabs(["Agent 1: Web Search", "Agent 2: Summary", "Agent 3: Final Report"])
        with tab1:
            st.write(search_results)
        with tab2:
            st.markdown(summary)
        with tab3:
            st.markdown(report)
    else:
        st.warning("Topic enter pannu pa")