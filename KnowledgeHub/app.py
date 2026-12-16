
import gradio as gr
from workflow import KnowledgeWorkflow

# Initialize the knowledge workflow
workflow = KnowledgeWorkflow()
workflow.load_knowledge()


def ask_question(question):
    return workflow.process_question(question)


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
    description="Ask questions about your Markdown knowledge base."
)


if __name__ == "__main__":
    demo.launch(share=False)
