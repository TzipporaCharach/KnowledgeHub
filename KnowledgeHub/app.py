
import gradio as gr
from router import KnowledgeRouter


# Initialize the KnowledgeHub router
router = KnowledgeRouter()


def ask_question(question):
    return router.route_question(question)


demo = gr.Interface(
    fn=ask_question,
    inputs=gr.Textbox(
        lines=2,
        placeholder="Ask a question about your documents...",
        label="Your Question"
    ),
    outputs=gr.Textbox(
        lines=12,
        label="Answer"
    ),
    title="KnowledgeHub - RAG Assistant",
    description=(
        "Ask questions about your Markdown knowledge base. "
        "The system uses structured and semantic retrieval."
    ),
    examples=[
        "List all decisions",
        "Which technology is used for the backend?",
        "What are the validation rules?",
        "What is the goal of the project?"
    ]
)


if __name__ == "__main__":
    demo.launch(share=False)
