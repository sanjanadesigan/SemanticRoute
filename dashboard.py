import streamlit as st
import requests
import pandas as pd

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="SemanticRoute",
    layout="wide"
)

st.title("SemanticRoute")
st.caption("Semantic caching and cost-aware LLM routing")
st.write("Actual API expenditure: ₹0")

st.header("Ask a question")

with st.form("query_form"):
    query = st.text_area("Enter your question")

    threshold = st.slider(
        "Similarity threshold",
        min_value=0.0,
        max_value=1.0,
        value=0.85,
        step=0.01
    )

    submitted = st.form_submit_button("Submit")

if submitted:
    if not query.strip():
        st.warning("Please enter a question.")

    else:
        try:
            with st.spinner("Processing request..."):
                response = requests.post(
                    f"{API_URL}/query",
                    json={
                        "query": query,
                        "threshold": threshold
                    },
                    timeout=300
                )

                response.raise_for_status()
                st.session_state["result"] = response.json()

        except requests.RequestException as error:
            st.error(str(error))

if "result" in st.session_state:
    result = st.session_state["result"]

    st.subheader("Answer")
    st.write(result["answer"])

    st.write(
        "Cache status:",
        "Hit" if result["cache_hit"] else "Miss"
    )

    st.write("Model:", result["model"])
    st.write("Complexity score:", result["complexity"])

    if result["similarity"] is not None:
        st.write("Similarity:", round(result["similarity"], 4))

    if result["matched_query"]:
        st.write("Matched query:", result["matched_query"])

    st.write("Input tokens:", result["input_tokens"])
    st.write("Output tokens:", result["output_tokens"])
    st.write("Latency:", round(result["latency"], 4), "seconds")
    st.write("Estimated cost: $" + format(result["cost"], ".8f"))

st.divider()
st.header("Analytics")

try:
    response = requests.get(
        f"{API_URL}/metrics",
        timeout=15
    )
    response.raise_for_status()
    metrics = response.json()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total requests", metrics["total_requests"])

    col2.metric(
        "Cache hit rate",
        f'{metrics["cache_hit_rate"]:.2f}%'
    )

    col3.metric("LLM calls", metrics["llm_calls"])

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Estimated cost",
        f'${metrics["total_cost"]:.8f}'
    )

    col5.metric(
        "Average latency",
        f'{metrics["average_latency"]:.3f} s'
    )

    col6.metric(
        "P95 latency",
        f'{metrics["p95_latency"]:.3f} s'
    )

    st.write("Small model calls:", metrics["small_model_calls"])
    st.write("Large model calls:", metrics["large_model_calls"])
    st.write("Total input tokens:", metrics["input_tokens"])
    st.write("Total output tokens:", metrics["output_tokens"])

    st.subheader("Request history")

    response = requests.get(
        f"{API_URL}/logs",
        timeout=15
    )
    response.raise_for_status()
    logs = response.json()

    if logs:
        df = pd.DataFrame(logs)
        st.dataframe(df, width="stretch")

    else:
        st.info("No requests recorded yet.")

    st.caption(
        "Latency is measured locally. Monetary costs are "
        "estimates based on hypothetical API pricing."
    )

except requests.RequestException:
    st.error("Cannot connect to FastAPI. Start the backend first.")