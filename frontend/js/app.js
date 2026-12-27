const API_URL = "https://enterprise-ai-engine-63pm.onrender.com/api";
const TOKEN_KEY = "documind_token";

// Not logged in? Send the visitor to the login page.
if (!localStorage.getItem(TOKEN_KEY)) {
  window.location.replace("login.html");
}

// Same as fetch(), but adds the login token and handles expired logins.
async function apiFetch(path, options = {}) {
  const headers = {
    ...(options.headers || {}),
    Authorization: `Bearer ${localStorage.getItem(TOKEN_KEY)}`,
  };
  const response = await fetch(`${API_URL}${path}`, { ...options, headers });
  if (response.status === 401) {
    localStorage.removeItem(TOKEN_KEY);
    window.location.replace("login.html");
  }
  return response;
}

const fileInput = document.getElementById("pdfFile");
const uploadButton = document.getElementById("uploadButton");
const uploadMessage = document.getElementById("uploadMessage");
const documentList = document.getElementById("documentList");
const chunkCount = document.getElementById("chunkCount");
const questionForm = document.getElementById("questionForm");
const questionInput = document.getElementById("questionInput");
const conversation = document.getElementById("conversation");

fileInput.addEventListener("change", () => {
  if (fileInput.files.length) {
    uploadMessage.textContent = `Selected: ${fileInput.files[0].name}`;
  }
});

uploadButton.addEventListener("click", async () => {
  const file = fileInput.files[0];
  if (!file) {
    uploadMessage.textContent = "Choose a PDF file first.";
    return;
  }

  const formData = new FormData();
  formData.append("file", file);
  uploadButton.disabled = true;
  uploadButton.textContent = "Uploading...";

  try {
    const response = await apiFetch("/documents/upload", {
      method: "POST",
      body: formData,
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Upload failed");

    uploadMessage.textContent = `${data.filename} uploaded. ${data.chunks_added} text chunks created.`;
    fileInput.value = "";
    await loadDocuments();
  } catch (error) {
    uploadMessage.textContent = `Error: ${error.message}`;
  } finally {
    uploadButton.disabled = false;
    uploadButton.textContent = "Upload document";
  }
});

async function loadDocuments() {
  try {
    const response = await apiFetch("/documents");
    const data = await response.json();
    chunkCount.textContent = `${data.total_chunks} chunks`;
    documentList.innerHTML = "";

    if (!data.documents.length) {
      documentList.innerHTML =
        '<li class="empty">No documents uploaded yet.</li>';
      return;
    }

    data.documents.forEach((name) => {
      const item = document.createElement("li");
      item.textContent = `▤  ${name}`;
      documentList.appendChild(item);
    });
  } catch {
    documentList.innerHTML =
      '<li class="empty">Could not connect to backend.</li>';
  }
}

questionForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = questionInput.value.trim();
  if (!question) return;

  addBubble(question, "user-bubble");
  questionInput.value = "";
  const loading = addBubble("Searching your documents...", "bot-bubble");

  try {
    const response = await apiFetch("/chat/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Question failed");

    loading.textContent = data.answer;
    if (data.sources.length) {
      const source = document.createElement("div");
      source.className = "source";
      source.textContent = `Sources: ${data.sources.join(", ")}`;
      loading.appendChild(source);
    }
  } catch (error) {
    loading.textContent = `Error: ${error.message}. Is the backend running?`;
  }
});

function addBubble(message, className) {
  const bubble = document.createElement("div");
  bubble.className = `bubble ${className}`;
  bubble.textContent = message;
  conversation.appendChild(bubble);
  conversation.scrollTop = conversation.scrollHeight;
  return bubble;
}

document.querySelectorAll(".suggestion").forEach((button) => {
  button.addEventListener("click", () => {
    questionInput.value = button.textContent;
    questionInput.focus();
  });
});

loadDocuments();
