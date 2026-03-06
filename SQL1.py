# Install required libraries
!pip install gradio reportlab

import gradio as gr
from datetime import datetime
from reportlab.pdfgen import canvas

# -----------------------------
# Store Query History
# -----------------------------
query_history = []

# -----------------------------
# Generate SQL Query
# -----------------------------
def generate_sql(query):

    q = query.lower()

    if "user" in q:
        table = "users"
    elif "transaction" in q:
        table = "transactions"
    elif "product" in q:
        table = "products"
    elif "order" in q:
        table = "orders"
    else:
        table = "users"

    sql = f"SELECT * FROM {table} LIMIT 10"

    if "last month" in q:
        sql = "SELECT * FROM users WHERE DATE(signup_date) >= DATE('now','-1 month') LIMIT 10"

    return sql


# -----------------------------
# Process User Query
# -----------------------------
def process_query(user_query, history):

    sql = generate_sql(user_query)

    response = f"SQL GENERATED\n\n{sql}"

    history.append((user_query, response))

    query_history.append({
        "query": user_query,
        "sql": sql,
        "time": datetime.now()
    })

    return history


# -----------------------------
# Clear Chat
# -----------------------------
def clear_chat():
    query_history.clear()
    return []


# -----------------------------
# Download PDF
# -----------------------------
def download_pdf():

    filename = "sql_queries.pdf"

    c = canvas.Canvas(filename)
    y = 800

    for q in query_history:
        text = f"{q['query']} -> {q['sql']}"
        c.drawString(50, y, text)
        y -= 30

    c.save()

    return filename


# -----------------------------
# Download TXT
# -----------------------------
def download_txt():

    filename = "sql_queries.txt"

    with open(filename, "w") as f:
        for q in query_history:
            f.write(f"{q['query']} -> {q['sql']}\n")

    return filename


# -----------------------------
# Create Interface
# -----------------------------
with gr.Blocks(title="SQL Query Generator") as demo:

    gr.Markdown("# SQL Query Generator")
    gr.Markdown("Natural Language → SQL Query")

    with gr.Row():

        # Chat Section
        with gr.Column(scale=3):

            chatbot = gr.Chatbot(height=450)

            with gr.Row():

                query_input = gr.Textbox(
                    label="Natural Language Request",
                    placeholder="Show me all users who signed up last month",
                    lines=2
                )

                send_btn = gr.Button("Generate SQL")

            send_btn.click(process_query,
                           inputs=[query_input, chatbot],
                           outputs=[chatbot])

            query_input.submit(process_query,
                               inputs=[query_input, chatbot],
                               outputs=[chatbot])

        # Right Control Panel
        with gr.Column(scale=1):

            gr.Markdown("### Controls")

            clear_btn = gr.Button("Clear History")
            clear_btn.click(clear_chat, outputs=[chatbot])

            gr.Markdown("### Export")

            pdf_btn = gr.Button("Download PDF")
            txt_btn = gr.Button("Download TXT")

            pdf_file = gr.File()
            txt_file = gr.File()

            pdf_btn.click(download_pdf, outputs=pdf_file)
            txt_btn.click(download_txt, outputs=txt_file)

            gr.Markdown("### Schema Info")

            gr.Markdown("""
Tables:
- users
- orders
- products
- transactions
""")

# Run the app
demo.launch(share=True)