// Used by login.html and register.html.
const API_URL = "https://enterprise-ai-engine-63pm.onrender.com/api";
const TOKEN_KEY = "documind_token";

const form = document.getElementById("authForm");
const message = document.getElementById("authMessage");
const isRegister = form.dataset.mode === "register";

// Already logged in? Go straight to the workspace.
if (localStorage.getItem(TOKEN_KEY)) {
  window.location.replace("index.html");
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  message.textContent = "";

  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;
  const body = { email, password };

  if (isRegister) {
    body.name = document.getElementById("name").value.trim();
    if (!body.name) return showError("Please enter your name.");
    if (password.length < 8)
      return showError("Password must be at least 8 characters.");
    if (password !== document.getElementById("confirm").value)
      return showError("Passwords do not match.");
  }
  if (!email || !password) return showError("Please fill in all fields.");

  const button = form.querySelector("button");
  button.disabled = true;

  try {
    const response = await fetch(
      `${API_URL}/auth/${isRegister ? "register" : "login"}`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      },
    );
    const data = await response.json();
    if (!response.ok) throw new Error(readError(data));

    localStorage.setItem(TOKEN_KEY, data.token);
    window.location.replace("index.html");
  } catch (error) {
    showError(
      error.message === "Failed to fetch"
        ? "Could not connect to the backend."
        : error.message,
    );
  } finally {
    button.disabled = false;
  }
});

function showError(text) {
  message.textContent = text;
}

// FastAPI sends either a string or a list of validation problems.
function readError(data) {
  if (typeof data.detail === "string") return data.detail;
  if (Array.isArray(data.detail) && data.detail.length) {
    return data.detail[0].msg.replace("Value error, ", "");
  }
  return "Something went wrong.";
}
