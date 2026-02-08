import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import scrolledtext
from PIL import Image, ImageTk
import fitz
import threading
import requests
import json


class PDFViewer(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PDF Summarizer & Chat")
        self.geometry("1200x700")

        toolbar = tk.Frame(self)
        toolbar.pack(side=tk.TOP, fill=tk.X)

        tk.Button(toolbar, text="Open", command=self.open_file).pack(side=tk.LEFT, padx=4, pady=4)
        tk.Button(toolbar, text="Prev", command=self.prev_page).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Next", command=self.next_page).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Zoom +", command=lambda: self.set_zoom(1.25)).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Zoom -", command=lambda: self.set_zoom(0.8)).pack(side=tk.LEFT, padx=2)

        self.page_label = tk.Label(toolbar, text="Page: 0/0")
        self.page_label.pack(side=tk.LEFT, padx=8)

        self.canvas_frame = tk.Frame(self)
        self.canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Right-side chat panel
        self.side_panel = tk.Frame(self, bg="white")
        self.side_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=4, pady=4)

        # Config section
        config_frame = tk.Frame(self.side_panel, bg="white")
        config_frame.pack(fill=tk.X, pady=(0, 8))

        tk.Label(config_frame, text="Ollama Host:", bg="white").pack(anchor="w")
        self.host_entry = tk.Entry(config_frame)
        self.host_entry.insert(0, "http://127.0.0.1:11434")
        self.host_entry.pack(fill=tk.X)

        tk.Label(config_frame, text="Model:", bg="white").pack(anchor="w", pady=(6, 0))
        self.model_entry = tk.Entry(config_frame)
        self.model_entry.insert(0, "")
        self.model_entry.pack(fill=tk.X)

        # Chat display
        tk.Label(self.side_panel, text="Chat", bg="white", font=("Arial", 12, "bold")).pack(anchor="w", pady=(4, 0))
        self.chat_display = scrolledtext.ScrolledText(
            self.side_panel, width=50, height=25, state=tk.DISABLED, wrap=tk.WORD, bg="white", fg="black"
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True, pady=(4, 8))
        
        # Configure text tags for styling
        self.chat_display.tag_config("user", foreground="#0066cc", font=("Arial", 10, "bold"))
        self.chat_display.tag_config("assistant", foreground="#009900", font=("Arial", 10, "bold"))
        self.chat_display.tag_config("system", foreground="gray", font=("Arial", 9, "italic"))

        # Input section
        input_frame = tk.Frame(self.side_panel, bg="white")
        input_frame.pack(fill=tk.X, pady=(0, 4))

        self.query_entry = tk.Entry(input_frame)
        self.query_entry.pack(fill=tk.BOTH, expand=True, pady=(0, 4))
        self.query_entry.bind("<Return>", lambda e: self.send_message())

        button_frame = tk.Frame(input_frame, bg="white")
        button_frame.pack(fill=tk.X)
        tk.Button(button_frame, text="Send", command=self.send_message).pack(side=tk.LEFT, padx=(0, 2))
        tk.Button(button_frame, text="Clear Chat", command=self.clear_chat).pack(side=tk.LEFT)

        self.vbar = tk.Scrollbar(self.canvas_frame, orient=tk.VERTICAL)
        self.vbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.hbar = tk.Scrollbar(self.canvas_frame, orient=tk.HORIZONTAL)
        self.hbar.pack(side=tk.BOTTOM, fill=tk.X)

        self.canvas = tk.Canvas(self.canvas_frame, bg='grey', yscrollcommand=self.vbar.set, xscrollcommand=self.hbar.set)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.vbar.config(command=self.canvas.yview)
        self.hbar.config(command=self.canvas.xview)

        self.doc = None
        self.page_index = 0
        self.zoom = 1.0
        self.photo = None
        self.doc_text = ""
        
        # Conversation history: list of (role, message) tuples
        self.conversation_history = []

        self.bind("<Left>", lambda e: self.prev_page())
        self.bind("<Right>", lambda e: self.next_page())
        self.bind("<Control-plus>", lambda e: self.set_zoom(1.25))
        self.bind("<Control-minus>", lambda e: self.set_zoom(0.8))

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if not path:
            return
        try:
            self.doc = fitz.open(path)
            self.page_index = 0
            self.zoom = 1.0
            # extract text in background
            threading.Thread(target=self._extract_text_from_doc, args=(self.doc,), daemon=True).start()
            self.show_page()
        except Exception as e:
            messagebox.showerror("Error", f"Unable to open PDF:\n{e}")

    def _extract_text_from_doc(self, doc):
        try:
            texts = []
            for i in range(doc.page_count):
                try:
                    page = doc.load_page(i)
                    texts.append(page.get_text())
                except Exception:
                    continue
            self.doc_text = "\n\n".join(texts)
            self._append_chat_system("Document loaded. You can now chat with the agent about it.")
        except Exception as e:
            self._append_chat_system(f"Failed to extract text: {e}")

    def show_page(self):
        if not self.doc:
            return
        page = self.doc.load_page(self.page_index)
        mat = fitz.Matrix(self.zoom, self.zoom)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        self.photo = ImageTk.PhotoImage(img)

        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self.photo)
        self.canvas.config(scrollregion=(0, 0, pix.width, pix.height))
        self.page_label.config(text=f"Page: {self.page_index+1}/{self.doc.page_count}")

    def prev_page(self):
        if not self.doc:
            return
        if self.page_index > 0:
            self.page_index -= 1
            self.show_page()

    def next_page(self):
        if not self.doc:
            return
        if self.page_index < self.doc.page_count - 1:
            self.page_index += 1
            self.show_page()

    def set_zoom(self, factor):
        if not self.doc:
            return
        self.zoom *= factor
        self.zoom = max(0.1, min(self.zoom, 5.0))
        self.show_page()

    def _append_chat(self, role, text):
        """Append a message to chat display with tag-based styling."""
        def _do():
            self.chat_display.config(state=tk.NORMAL)
            tag = "user" if role == "User" else ("assistant" if role == "Assistant" else "system")
            self.chat_display.insert(tk.END, f"{role}: ", tag)
            self.chat_display.insert(tk.END, f"{text}\n\n")
            self.chat_display.see(tk.END)
            self.chat_display.config(state=tk.DISABLED)
        self.after(0, _do)

    def _append_chat_system(self, text):
        self._append_chat("System", text)

    def clear_chat(self):
        """Clear conversation history and display."""
        self.conversation_history = []
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete(1.0, tk.END)
        self.chat_display.config(state=tk.DISABLED)
        self.query_entry.delete(0, tk.END)
        self._append_chat_system("Chat cleared. Ready for new conversation.")

    def send_message(self):
        """Send user message and get agent response."""
        message = self.query_entry.get().strip()
        if not message:
            return
        if not self.doc_text:
            messagebox.showinfo("No document", "Please open a PDF first.")
            return
        
        model = self.model_entry.get().strip()
        host = self.host_entry.get().strip()
        if not model or not host:
            messagebox.showinfo("Config", "Please set Ollama Host and Model.")
            return
        
        # Clear input and add user message to display and history
        self.query_entry.delete(0, tk.END)
        self._append_chat("User", message)
        self.conversation_history.append(("User", message))
        
        # Get response in background
        def _job():
            response = self._get_agent_response(host, model, message)
            self._append_chat("Assistant", response)
            self.conversation_history.append(("Assistant", response))
        
        threading.Thread(target=_job, daemon=True).start()

    def _get_agent_response(self, host, model, user_message):
        """Build prompt from conversation history and document, call Ollama."""
        try:
            # Build conversation context
            conv_lines = []
            for role, msg in self.conversation_history[-4:]:  # last 4 turns for context
                conv_lines.append(f"{role}: {msg}")
            conversation = "\n".join(conv_lines)
            
            # Build full prompt
            system_instruction = (
                "You are a helpful assistant. Answer questions based on the provided document. "
                "Be concise and clear. If the document doesn't contain relevant information, say so."
            )
            prompt = (
                f"{system_instruction}\n\n"
                f"Document:\n{self._trim_text(self.doc_text)}\n\n"
                f"Conversation:\n{conversation}\n\n"
                f"Assistant:"
            )
            
            # Call Ollama
            resp = self._call_ollama(host, model, prompt)
            return self._extract_response_text(resp)
        except Exception as e:
            return f"Error: {e}"

    def _trim_text(self, text, max_chars=15000):
        if not text:
            return "[No document text]"
        if len(text) <= max_chars:
            return text
        return text[:max_chars] + "\n\n[Document truncated...]"

    def _call_ollama(self, host, model, prompt):
        """Call Ollama HTTP API."""
        try:
            url = host.rstrip("/") + "/api/generate"
            payload = {"model": model, "prompt": prompt, "stream": False}
            headers = {"Content-Type": "application/json"}
            resp = requests.post(url, json=payload, headers=headers, timeout=120)
            if resp.status_code != 200:
                return f"Error: {resp.status_code}"
            try:
                data = resp.json()
                if isinstance(data, dict) and "response" in data:
                    return data["response"]
                return json.dumps(data)
            except Exception:
                return resp.text
        except requests.exceptions.Timeout:
            return "Timeout: Ollama took too long to respond."
        except requests.exceptions.ConnectionError:
            return "Connection Error: Could not reach Ollama. Ensure it's running at the configured host."
        except Exception as e:
            return f"Failed to call Ollama: {e}"

    def _extract_response_text(self, text):
        """Extract readable text from response."""
        if not text:
            return ""
        stripped = text.strip()
        # Try JSON parse
        if (stripped.startswith('{') and stripped.endswith('}')) or (stripped.startswith('[') and stripped.endswith(']')):
            try:
                data = json.loads(stripped)
                if isinstance(data, dict):
                    for key in ("response", "text", "result", "content"):
                        if key in data and isinstance(data[key], str):
                            return data[key]
            except Exception:
                pass
        return text

if __name__ == "__main__":
    app = PDFViewer()
    app.mainloop()
