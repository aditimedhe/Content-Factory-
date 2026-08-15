import json
import tempfile
from pathlib import Path

import gradio as gr

from content_factory import run_full_pipeline, validate_run_log


def run_pipeline_for_gradio(raw_query: str, max_revisions: int = 3):
    temp_dir = Path(tempfile.mkdtemp(prefix="content_factory_gradio_"))
    html_output_path = temp_dir / "itinerary.html"

    result = run_full_pipeline(
        raw_query,
        max_revisions=max_revisions,
        html_output_path=str(html_output_path),
    )

    try:
        validate_run_log(result)
        validation_message = "Run log schema is valid."
    except Exception as exc:
        validation_message = f"Run log validation failed: {exc}"

    status = result.get("final_status", "unknown")
    errors = result.get("errors", [])
    error_text = "\n".join(errors) if errors else "No errors."
    if validation_message and "failed" in validation_message.lower():
        error_text = f"{error_text}\n{validation_message}" if error_text else validation_message

    final_itinerary = result.get("final_itinerary", "")
    research_markdown = result.get("research", {}).get("markdown", "")
    final_html = result.get("final_html", "")
    run_log_json = json.dumps(result, indent=2, ensure_ascii=False)
    downloadable_html = str(html_output_path) if html_output_path.exists() else None

    return (
        status,
        error_text,
        final_itinerary,
        research_markdown,
        final_html,
        downloadable_html,
        run_log_json,
    )


def build_gradio_interface():
    with gr.Blocks(title="Content Factory Travel Itinerary") as demo:
        gr.Markdown("# Content Factory Travel Itinerary Generator")
        gr.Markdown(
            "Use the prompt below to build a complete travel plan, research summary, and downloadable self-contained HTML itinerary."
        )

        with gr.Row():
            with gr.Column(scale=3):
                query_input = gr.Textbox(
                    label="Travel Prompt",
                    placeholder="Enter the trip description, destination, dates, budget, and group type...",
                    lines=4,
                    value="",
                )
                max_revisions = gr.Slider(
                    minimum=1,
                    maximum=6,
                    step=1,
                    value=3,
                    label="Max Editor Revision Rounds",
                )
                submit_button = gr.Button("Generate Itinerary")

            with gr.Column(scale=2):
                status_output = gr.Textbox(label="Pipeline Status", interactive=False)
                errors_output = gr.Textbox(label="Pipeline Errors", interactive=False, lines=6)
                html_file_output = gr.File(label="Download HTML Itinerary")

        with gr.Accordion("Generated Itinerary", open=True):
            itinerary_output = gr.Markdown(label="Final Itinerary")

        with gr.Accordion("Research Summary", open=False):
            research_output = gr.Markdown(label="Research Notes")

        with gr.Accordion("Rendered HTML Preview", open=False):
            html_preview = gr.HTML(label="HTML Deliverable")

        with gr.Accordion("Run Log JSON", open=False):
            run_log_output = gr.Code(label="Pipeline Run Log", language="json")

        submit_button.click(
            fn=run_pipeline_for_gradio,
            inputs=[query_input, max_revisions],
            outputs=[
                status_output,
                errors_output,
                itinerary_output,
                research_output,
                html_preview,
                html_file_output,
                run_log_output,
            ],
        )

    return demo


def _find_open_port(start_port: int = 7860, max_port: int = 7870) -> int:
    import socket

    for port in range(start_port, max_port + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.bind(("0.0.0.0", port))
                return port
            except OSError:
                continue
    raise OSError(f"No available port found in range {start_port}-{max_port}")


if __name__ == "__main__":
    app = build_gradio_interface()
    port = _find_open_port()
    print(f"Launching Gradio on http://127.0.0.1:{port}")
    app.launch(server_name="127.0.0.1", server_port=port, share=True)
