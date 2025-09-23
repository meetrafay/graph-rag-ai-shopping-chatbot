import gradio as gr
import requests
import re
from typing import List, Tuple, Optional
import json

# Custom CSS for modern chatbot styling
custom_css = """
/* Modern dark theme with purple accents */
:root {
    --primary-color: #8b5cf6;
    --primary-glow: #a78bfa;
    --background-primary: #0f0f23;
    --background-secondary: #1a1a2e;
    --background-tertiary: #16213e;
    --text-primary: #ffffff;
    --text-secondary: #e2e8f0;
    --border-color: #374151;
}

/* Main container */
.gradio-container {
    background: linear-gradient(135deg, var(--background-primary) 0%, var(--background-secondary) 100%) !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

/* Header styling */
.header-container {
    background: rgba(26, 26, 46, 0.8) !important;
    backdrop-filter: blur(10px) !important;
    border-bottom: 1px solid var(--border-color) !important;
    padding: 1rem !important;
    border-radius: 12px 12px 0 0 !important;
}

.header-title {
    color: var(--text-primary) !important;
    font-size: 1.5rem !important;
    font-weight: 600 !important;
    margin: 0 !important;
    display: flex !important;
    align-items: center !important;
    gap: 0.75rem !important;
}

.header-subtitle {
    color: var(--text-secondary) !important;
    font-size: 0.875rem !important;
    margin-top: 0.25rem !important;
}

/* Chat interface */
.chatbot {
    background: var(--background-primary) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 0 0 12px 12px !important;
    min-height: 500px !important;
}

/* Message bubbles */
.message.user {
    background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-glow) 100%) !important;
    color: white !important;
    border-radius: 18px 18px 4px 18px !important;
    padding: 12px 16px !important;
    margin: 8px 0 !important;
    box-shadow: 0 2px 8px rgba(139, 92, 246, 0.3) !important;
    max-width: 80% !important;
    margin-left: auto !important;
}

.message.bot {
    background: linear-gradient(135deg, var(--background-tertiary) 0%, var(--background-secondary) 100%) !important;
    color: var(--text-primary) !important;
    border-radius: 18px 18px 18px 4px !important;
    padding: 12px 16px !important;
    margin: 8px 0 !important;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2) !important;
    max-width: 80% !important;
    margin-right: auto !important;
}

/* Input area */
.input-container {
    background: rgba(26, 26, 46, 0.8) !important;
    backdrop-filter: blur(10px) !important;
    border-top: 1px solid var(--border-color) !important;
    padding: 1rem !important;
    border-radius: 0 0 12px 12px !important;
}

/* Text input */
.gr-textbox {
    background: var(--background-tertiary) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 12px !important;
    color: var(--text-primary) !important;
    padding: 12px 16px !important;
    font-size: 14px !important;
}

.gr-textbox:focus {
    border-color: var(--primary-color) !important;
    box-shadow: 0 0 0 2px rgba(139, 92, 246, 0.2) !important;
}

/* Send button */
.gr-button {
    background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-glow) 100%) !important;
    border: none !important;
    border-radius: 12px !important;
    color: white !important;
    padding: 12px 24px !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 12px rgba(139, 92, 246, 0.3) !important;
}

.gr-button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 16px rgba(139, 92, 246, 0.4) !important;
}

/* Product images */
.product-image {
    max-width: 300px !important;
    border-radius: 12px !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2) !important;
    margin: 12px 0 !important;
}

.product-gallery {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin: 10px 0;
    justify-content: flex-start;
}

.product-image-container {
    flex: 0 0 auto;
    cursor: pointer;
    transition: transform 0.2s;
}

.product-image-container:hover {
    transform: scale(1.05);
}

.product-image {
    border: 2px solid var(--border-color);
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

/* Loading animation */
.loading-dots {
    display: inline-flex !important;
    gap: 4px !important;
    padding: 8px 0 !important;
}

.loading-dot {
    width: 6px !important;
    height: 6px !important;
    border-radius: 50% !important;
    background: var(--primary-color) !important;
    animation: typing 1.5s infinite !important;
}

.loading-dot:nth-child(2) { animation-delay: 0.2s !important; }
.loading-dot:nth-child(3) { animation-delay: 0.4s !important; }

@keyframes typing {
    0%, 60% { opacity: 1; transform: scale(1); }
    30% { opacity: 0.5; transform: scale(0.8); }
}

/* Smooth transitions */
* {
    transition: all 0.2s ease !important;
}

/* Hide gradio branding */
.gradio-container .gr-button[data-testid="clear-button"] {
    display: none !important;
}

footer {
    display: none !important;
}
"""

def extract_product_info(response: str) -> Tuple[str, List[str], List[str]]:
    """Extract product images and links from API response"""
    
    # Updated regex patterns for better URL extraction
    image_pattern = r'https?://[^\s,\'"<>]+\.(?:jpg|jpeg|png|gif)'
    product_pattern = r'(?:View here:|URL:)\s*(https?://[^\s,\'"<>]+)'
    
    # Extract URLs
    image_urls = re.findall(image_pattern, response)
    product_urls = re.findall(product_pattern, response)
    
    # Clean response text but preserve URL mentions
    cleaned_response = response
    for url in image_urls + product_urls:
        # Replace URLs with placeholders
        cleaned_response = cleaned_response.replace(url, '[Link]')
    
    # Remove any leftover URL indicators
    cleaned_response = re.sub(r'\(View here:.*?\)', '(View here: [Link])', cleaned_response)
    cleaned_response = re.sub(r'Images: .*?(?=\n|$)', 'Images: [See below]', cleaned_response)
    
    return cleaned_response.strip(), image_urls, product_urls

def format_message_with_media(message: str, images: List[str], links: List[str]) -> str:
    """Format message with embedded images and links"""
    formatted_parts = []
    
    # Add main message
    formatted_parts.append(message)
    
    # Add product images gallery if images exist
    if images:
        formatted_parts.append("\n\n**Product Images:**")
        image_gallery = '<div class="product-gallery">'
        for img_url in images[:4]:  # Limit to 4 images
            image_gallery += f"""
            <div class="product-image-container">
                <img src="{img_url}" 
                     alt="Product Image" 
                     class="product-image"
                     loading="lazy"
                     onclick="window.open('{img_url}', '_blank')"
                />
            </div>
            """
        image_gallery += '</div>'
        formatted_parts.append(image_gallery)
    
    # Add product links if they exist
    if links:
        formatted_parts.append("\n\n**Product Links:**")
        for idx, link in enumerate(links, 1):
            formatted_parts.append(f"🛍️ [View Product {idx}]({link})")
    
    return "\n".join(formatted_parts)

def chat_with_api(message: str, history: List[Tuple[str, str]]) -> Tuple[List[Tuple[str, str]], str]:
    """Send message to API and handle response"""
    if not message.strip():
        return history, ""
    
    try:
        response = requests.post(
            'http://0.0.0.0:8000/api/v1/chat',
            json={'query': message, 'session_id': 'session_2'},
            headers={'Content-Type': 'application/json'},
            timeout=30
        )

        
        if response.status_code == 200:
            data = response.json()
            api_response = data.get('response', 'No response received')
            print(f"API Response: {api_response}")
            # Extract and format media content
            # cleaned_text, images, links = extract_product_info(api_response)
            # formatted_response = format_message_with_media(cleaned_text, images, links)
            
            # Update history with formatted response
            history.append((message, api_response))
        else:
            error_msg = f"❌ API Error {response.status_code}: {response.text}"
            history.append((message, error_msg))
            
    except Exception as e:
        error_msg = f"❌ Error: {str(e)}"
        history.append((message, error_msg))
    
    return history, ""

def create_header():
    """Create the chatbot header"""
    return gr.HTML("""
    <div class="header-container">
        <div class="header-title">
            🤖 AI Shopping Assistant
        </div>
        <div class="header-subtitle">
            Your personal product discovery companion
        </div>
    </div>
    """)

# Create Gradio interface
def create_chatbot():
    with gr.Blocks(css=custom_css, title="AI Shopping Assistant", theme=gr.themes.Base()) as demo:
        
        # Header
        create_header()
        
        # Chat interface
        chatbot = gr.Chatbot(
            value=[("", "Hello! I'm your AI shopping assistant. I can help you find the perfect products. What are you looking for today?")],
            label="",
            height=500,
            show_label=False,
            container=True,
            bubble_full_width=False,
            render_markdown=True,
            elem_classes=["chatbot"]
        )
        
        # Input area
        with gr.Row(elem_classes=["input-container"]):
            with gr.Column(scale=9):
                msg = gr.Textbox(
                    placeholder="Ask me about any product you're looking for...",
                    label="",
                    show_label=False,
                    container=False,
                    elem_classes=["gr-textbox"]
                )
            with gr.Column(scale=1, min_width=80):
                send_btn = gr.Button(
                    "Send",
                    variant="primary",
                    elem_classes=["gr-button"]
                )
        
        # Event handlers
        def submit_and_clear(message, history):
            new_history, _ = chat_with_api(message, history)
            return new_history, ""
        
        # Button click event
        send_btn.click(
            submit_and_clear,
            inputs=[msg, chatbot],
            outputs=[chatbot, msg]
        )
        
        # Enter key event
        msg.submit(
            submit_and_clear,
            inputs=[msg, chatbot],
            outputs=[chatbot, msg]
        )
        
        # Add some example prompts
        gr.Examples(
            examples=[
                "I'm looking for a pink jacket under $100",
                "Show me some trendy sneakers",
                "I need a formal dress for a wedding",
                "Find me a cozy winter sweater",
                "Looking for gaming accessories"
            ],
            inputs=msg,
            label="💡 Try these examples:"
        )
        
        # Footer info
        gr.HTML("""
        <div style="text-align: center; padding: 20px; color: #9ca3af; font-size: 0.875rem;">
            <p>🚀 <strong>AI Shopping Assistant</strong> - Powered by Advanced AI</p>
            <p>💡 <em>Ask about any product and I'll help you find the perfect match!</em></p>
        </div>
        """)
    
    return demo

if __name__ == "__main__":
    # Create and launch the chatbot
    demo = create_chatbot()
    
    print("🚀 Starting AI Shopping Assistant...")
    print("📍 Make sure your API server is running at: http://localhost:8000/api/v1/chat")
    print("🌟 Opening chatbot interface...")
    
    # Launch with custom settings
    demo.launch(
        server_name="0.0.0.0",  # Allow access from any IP
        server_port=7860,       # Default Gradio port
        share=False,            # Set to True for public sharing
        inbrowser=True,         # Auto-open in browser
        show_error=True,        # Show detailed errors
        quiet=False             # Show startup logs
    )