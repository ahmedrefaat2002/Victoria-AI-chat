
const chat = document.getElementById("chat");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const clearBtn = document.getElementById("clearBtn");
let isSending = false;

async function sendMessage() {
    const message = userInput.value.trim();

    if (message === "" || isSending) {
        return;
    }

    addMessage(message, "user");
    userInput.value = "";
    isSending = true;
    setControlsDisabled(true);

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        });
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "The offline helper couldn't answer.");
        }
        if (typeof data.reply !== "string" || data.reply.trim() === "") {
            throw new Error("The Python app returned an empty answer.");
        }
        if (data.search_url !== undefined && !isGoogleSearchUrl(data.search_url)) {
            throw new Error("The app returned an invalid Google Search link.");
        }

        addMessage(data.reply, "assistant", data.search_url);
    } catch (error) {
        const messageText = error instanceof TypeError
            ? "Can't reach the local Python app. Start it with: .\\.venv\\Scripts\\python.exe app.py"
            : error.message;
        addMessage(messageText || "The offline helper couldn't answer. Please try again.", "assistant");
    } finally {
        isSending = false;
        setControlsDisabled(false);
        userInput.focus();
    }
}

function addMessage(text, sender, searchUrl) {
    const messageDiv = document.createElement("div");
    messageDiv.classList.add("message", sender);
    messageDiv.textContent = text;

    if (searchUrl) {
        const link = document.createElement("a");
        link.href = searchUrl;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = "Open Google Search results";
        messageDiv.appendChild(link);
    }

    chat.appendChild(messageDiv);
    chat.scrollTop = chat.scrollHeight;
}

function isGoogleSearchUrl(value) {
    try {
        const url = new URL(value);
        return url.protocol === "https:" &&
            url.hostname === "www.google.com" &&
            url.pathname === "/search";
    } catch {
        return false;
    }
}

function setControlsDisabled(disabled) {
    sendBtn.disabled = disabled;
    clearBtn.disabled = disabled;
    userInput.disabled = disabled;
}

sendBtn.addEventListener("click", sendMessage);

userInput.addEventListener("keydown", function(event) {
    if (event.key === "Enter") {
        sendMessage();
    }
});

clearBtn.addEventListener("click", function() {
    chat.innerHTML = "";
    addMessage(
        "Hello, darling 😘 I am Victoria AI! ❤️ I can reply to greetings in English or Spanish, share basic period guidance, and find Google Search results about women's and girls' health. Health information is general, not a diagnosis or treatment. Avoid sharing names or identifying details.",
        "assistant"
    );
});
