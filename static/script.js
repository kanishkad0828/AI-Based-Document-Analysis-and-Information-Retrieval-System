
/* =========================================
   DOCINTEL AI - WORKSPACE JAVASCRIPT
   ========================================= */

document.addEventListener("DOMContentLoaded", function () {

    initializeSidebar();
    initializeUpload();
    initializeChat();
    initializeCopyText();

});


/* =========================================
   COMMON UTILITIES
   ========================================= */

function getElement(id) {
    return document.getElementById(id);
}


let toastTimer;


function showToast(message) {

    const toast = getElement("toastNotification");
    const toastMessage = getElement("toastMessage");

    if (!toast || !toastMessage) {
        return;
    }

    toastMessage.textContent = message;
    toast.hidden = false;

    clearTimeout(toastTimer);

    toastTimer = setTimeout(function () {

        toast.hidden = true;

    }, 3000);

}


function formatFileSize(bytes) {

    if (bytes === 0) {
        return "0 Bytes";
    }

    const units = ["Bytes", "KB", "MB", "GB"];

    const index = Math.min(
        Math.floor(Math.log(bytes) / Math.log(1024)),
        units.length - 1
    );

    const size = bytes / Math.pow(1024, index);

    return size.toFixed(2) + " " + units[index];

}


/* =========================================
   RESPONSIVE SIDEBAR
   ========================================= */

function initializeSidebar() {

    const sidebar = getElement("sidebar");
    const menuToggle = getElement("menuToggle");
    const overlay = getElement("sidebarOverlay");

    if (!sidebar || !menuToggle || !overlay) {
        return;
    }


    function closeSidebar() {

        sidebar.classList.remove("open");

        overlay.hidden = true;

        menuToggle.setAttribute(
            "aria-expanded",
            "false"
        );

    }


    menuToggle.addEventListener("click", function () {

        const isOpen = sidebar.classList.toggle("open");

        overlay.hidden = !isOpen;

        menuToggle.setAttribute(
            "aria-expanded",
            String(isOpen)
        );

    });


    overlay.addEventListener("click", closeSidebar);


    document.addEventListener("keydown", function (event) {

        if (event.key === "Escape") {
            closeSidebar();
        }

    });


    document.querySelectorAll(".sidebar-nav a")
        .forEach(function (link) {

            link.addEventListener("click", function () {

                if (link.getAttribute("href").startsWith("#")) {

                    document.querySelectorAll(".nav-item")
                        .forEach(function (item) {

                            item.classList.remove("active");

                        });

                    link.classList.add("active");

                }

                if (window.innerWidth <= 900) {
                    closeSidebar();
                }

            });

        });


    window.addEventListener("resize", function () {

        if (window.innerWidth > 900) {
            closeSidebar();
        }

    });

}


/* =========================================
   DOCUMENT UPLOAD FUNCTIONALITY
   ========================================= */

function initializeUpload() {

    const uploadForm = getElement("uploadForm");

    if (!uploadForm) {
        return;
    }


    const fileInput = getElement("fileInput");
    const browseButton = getElement("browseButton");
    const dropZone = getElement("dropZone");
    const filePreview = getElement("filePreview");
    const fileName = getElement("fileName");
    const fileSize = getElement("fileSize");
    const removeFile = getElement("removeFile");
    const fileError = getElement("fileError");
    const analyzeButton = getElement("analyzeButton");
    const processingOverlay = getElement("processingOverlay");

    let uploading = false;


    function showFileError(message) {

        fileError.textContent = message;
        fileError.hidden = false;

    }


    function hideFileError() {

        fileError.textContent = "";
        fileError.hidden = true;

    }


    function resetFile() {

        fileInput.value = "";

        filePreview.hidden = true;

        fileName.textContent = "";
        fileSize.textContent = "";

        analyzeButton.disabled = true;

        hideFileError();

    }


    function validateFile(file) {

        if (!file) {
            return false;
        }

        const extension = file.name
            .split(".")
            .pop()
            .toLowerCase();

        if (!["pdf", "docx"].includes(extension)) {

            resetFile();

            showFileError(
                "Please select a PDF or DOCX document."
            );

            return false;

        }

        if (file.size === 0) {

            resetFile();

            showFileError(
                "The selected document is empty."
            );

            return false;

        }

        return true;

    }


    function displayFile(file) {

        if (!validateFile(file)) {
            return;
        }

        hideFileError();

        fileName.textContent = file.name;

        fileSize.textContent = formatFileSize(file.size);

        filePreview.hidden = false;

        analyzeButton.disabled = false;

    }


    /* Browse Files */

    browseButton.addEventListener("click", function () {

        if (!uploading) {
            fileInput.click();
        }

    });


    fileInput.addEventListener("change", function () {

        if (fileInput.files.length > 0) {

            displayFile(fileInput.files[0]);

        } else {

            resetFile();

        }

    });


    /* Remove Selected File */

    removeFile.addEventListener("click", function () {

        if (!uploading) {
            resetFile();
        }

    });


    /* Drag and Drop */

    ["dragenter", "dragover"].forEach(function (eventName) {

        dropZone.addEventListener(eventName, function (event) {

            event.preventDefault();

            if (!uploading) {
                dropZone.classList.add("drag-over");
            }

        });

    });


    ["dragleave", "drop"].forEach(function (eventName) {

        dropZone.addEventListener(eventName, function (event) {

            event.preventDefault();

            dropZone.classList.remove("drag-over");

        });

    });


    dropZone.addEventListener("drop", function (event) {

        if (uploading) {
            return;
        }

        const files = event.dataTransfer.files;

        if (files.length === 0) {
            return;
        }

        if (files.length > 1) {

            showFileError(
                "Please upload one document at a time."
            );

            return;

        }

        const file = files[0];

        if (!validateFile(file)) {
            return;
        }

        try {

            const dataTransfer = new DataTransfer();

            dataTransfer.items.add(file);

            fileInput.files = dataTransfer.files;

            displayFile(file);

        } catch (error) {

            showFileError(
                "Drag-and-drop is unavailable. Please use Browse files."
            );

        }

    });


    /* Prevent Accidental Browser File Navigation */

    window.addEventListener("dragover", function (event) {

        event.preventDefault();

    });


    window.addEventListener("drop", function (event) {

        event.preventDefault();

    });


    /* Submit Document */

    uploadForm.addEventListener("submit", function (event) {

        if (uploading) {

            event.preventDefault();
            return;

        }

        if (fileInput.files.length === 0) {

            event.preventDefault();

            showFileError(
                "Please select a document before continuing."
            );

            return;

        }

        if (!validateFile(fileInput.files[0])) {

            event.preventDefault();
            return;

        }

        uploading = true;

        analyzeButton.disabled = true;

        browseButton.disabled = true;

        removeFile.disabled = true;

        processingOverlay.hidden = false;

    });


    /* Reset Processing State on Browser Back */

    window.addEventListener("pageshow", function () {

        uploading = false;

        processingOverlay.hidden = true;

        browseButton.disabled = false;

        removeFile.disabled = false;

        if (fileInput.files.length > 0) {

            displayFile(fileInput.files[0]);

        } else {

            resetFile();

        }

    });

}


/* =========================================
   SECURE JSON COMMUNICATION
   ========================================= */

async function sendJSON(url, payload) {

    const csrfMeta = document.querySelector(
        'meta[name="csrf-token"]'
    );

    if (!csrfMeta) {

        throw new Error(
            "Security token is missing. Please reopen the workspace."
        );

    }


    const response = await fetch(url, {

        method: "POST",

        credentials: "same-origin",

        headers: {

            "Content-Type": "application/json",

            "Accept": "application/json",

            "X-CSRF-Token": csrfMeta.content

        },

        body: JSON.stringify(payload)

    });


    if (response.status === 401) {

        throw new Error(
            "Your login session has expired. Please sign in again."
        );

    }


    if (response.status === 403) {

        throw new Error(
            "You do not have permission to access this document."
        );

    }


    if (response.status === 404) {

        throw new Error(
            "Your document session is unavailable or has expired. Please upload the document again."
        );

    }


    const contentType = response.headers.get(
        "content-type"
    ) || "";


    if (!contentType.includes("application/json")) {

        if (response.status === 400) {

            throw new Error(
                "The request was rejected. Please reopen the workspace and try again."
            );

        }

        throw new Error(
            "The server returned an unexpected response."
        );

    }


    const data = await response.json();


    if (!response.ok || data.success === false) {

        throw new Error(

            data.error ||

            data.message ||

            "Something went wrong. Please try again."

        );

    }

    return data;

}


/* =========================================
   AI DOCUMENT CHAT
   ========================================= */

function initializeChat() {

    const chatSection = getElement("chat-section");

    if (!chatSection) {
        return;
    }


    const documentId = chatSection.dataset.documentId;
    const askUrl = chatSection.dataset.askUrl;
    const clearUrl = chatSection.dataset.clearUrl;

    const chatForm = getElement("chatForm");
    const chatMessages = getElement("chatMessages");
    const chatEmptyState = getElement("chatEmptyState");
    const questionInput = getElement("questionInput");
    const sendButton = getElement("sendButton");
    const typingIndicator = getElement("typingIndicator");
    const characterCount = getElement("characterCount");
    const chatError = getElement("chatError");

    const clearHistoryButton = getElement(
        "clearHistoryButton"
    );

    const clearHistoryDialog = getElement(
        "clearHistoryDialog"
    );

    const cancelClearHistory = getElement(
        "cancelClearHistory"
    );

    const confirmClearHistory = getElement(
        "confirmClearHistory"
    );

    let isBusy = false;


    /* User Avatar Initial */

    const userAvatar = document.querySelector(
        ".user-avatar"
    );

    const userInitial = userAvatar
        ? userAvatar.textContent.trim()
        : "U";


    /* Automatically Scroll to Latest Message */

    function scrollToBottom() {

        chatMessages.scrollTop = chatMessages.scrollHeight;

    }


    /* Display Chat Errors */

    function showChatError(message) {

        chatError.textContent = message;

        chatError.hidden = false;

    }


    function hideChatError() {

        chatError.textContent = "";

        chatError.hidden = true;

    }


    /* Update Clear History Button */

    function updateHistoryButton() {

        const messages = chatMessages.querySelectorAll(
            ".chat-message"
        );

        clearHistoryButton.disabled =

            isBusy || messages.length === 0;

    }


    /* Update Question Character Count */

    function updateCharacterCount() {

        characterCount.textContent =

            questionInput.value.length + " / 2000";

    }


    /* Automatically Resize Text Area */

    function resizeInput() {

        questionInput.style.height = "auto";

        questionInput.style.height = Math.min(

            questionInput.scrollHeight,

            150

        ) + "px";

    }


    /* Disable Controls While Processing */

    function setBusy(busy) {

        isBusy = busy;

        sendButton.disabled = busy;

        questionInput.disabled = busy;

        confirmClearHistory.disabled = busy;

        document.querySelectorAll(".suggestion-button")

            .forEach(function (button) {

                button.disabled = busy;

            });

        updateHistoryButton();

    }


    /* Create Message Elements Safely */

    function createMessage(role, message) {

        const messageRow = document.createElement("div");

        messageRow.className =

            "chat-message " +

            (role === "user" ? "user-message" : "ai-message");


        /* Message Avatar */

        const avatar = document.createElement("div");

        avatar.className =

            "message-avatar " +

            (role === "user"

                ? "user-message-avatar"

                : "ai-message-avatar");


        if (role === "user") {

            avatar.textContent = userInitial;

        } else {

            const robotIcon = document.createElement("i");

            robotIcon.className = "fa-solid fa-robot";

            avatar.appendChild(robotIcon);

        }


        /* Message Body */

        const body = document.createElement("div");

        body.className = "message-body";


        /* Author */

        const author = document.createElement("div");

        author.className = "message-author";

        author.textContent =

            role === "user" ? "You" : "DocIntel AI";


        /* Message Bubble */

        const bubble = document.createElement("div");

        bubble.className = "message-bubble";

        bubble.textContent = message;


        body.appendChild(author);

        body.appendChild(bubble);


        /* Copy Button for AI Answers */

        if (role === "ai") {

            const actions = document.createElement("div");

            actions.className = "message-actions";


            const copyButton = document.createElement("button");

            copyButton.type = "button";

            copyButton.className = "copy-message-button";

            copyButton.setAttribute(
                "aria-label",
                "Copy AI response"
            );


            const copyIcon = document.createElement("i");

            copyIcon.className = "fa-regular fa-copy";


            const copyLabel = document.createElement("span");

            copyLabel.textContent = "Copy";


            copyButton.appendChild(copyIcon);

            copyButton.appendChild(copyLabel);

            actions.appendChild(copyButton);

            body.appendChild(actions);

        }


        messageRow.appendChild(avatar);

        messageRow.appendChild(body);

        return messageRow;

    }


    /* Append New Conversation Message */

    function appendMessage(role, message) {

        chatEmptyState.hidden = true;

        const messageElement = createMessage(
            role,
            message
        );

        chatMessages.appendChild(messageElement);

        scrollToBottom();

        updateHistoryButton();

        return messageElement;

    }


    /* Synchronize Conversation with Backend */

    function renderHistory(history) {

        chatMessages.querySelectorAll(".chat-message")

            .forEach(function (message) {

                message.remove();

            });


        chatEmptyState.hidden = history.length > 0;


        history.forEach(function (item) {

            if (

                typeof item.question === "string" &&

                typeof item.answer === "string"

            ) {

                chatMessages.appendChild(

                    createMessage("user", item.question)

                );

                chatMessages.appendChild(

                    createMessage("ai", item.answer)

                );

            }

        });


        scrollToBottom();

        updateHistoryButton();

    }


    /* =====================================
       SEND QUESTION TO GEMINI THROUGH FLASK
       ===================================== */

    async function askQuestion() {

        if (isBusy) {
            return;
        }


        const question = questionInput.value.trim();


        if (!question) {

            showChatError("Please enter a question.");

            return;

        }


        if (question.length > 2000) {

            showChatError(
                "Your question must not exceed 2000 characters."
            );

            return;

        }


        hideChatError();

        setBusy(true);


        const pendingMessage = appendMessage(
            "user",
            question
        );


        questionInput.value = "";

        updateCharacterCount();

        resizeInput();

        typingIndicator.hidden = false;


        try {

            const data = await sendJSON(askUrl, {

                document_id: documentId,

                question: question

            });


            if (typeof data.answer !== "string") {

                throw new Error(
                    "The AI response was unavailable."
                );

            }


            if (Array.isArray(data.history)) {

                renderHistory(data.history);

            } else {

                appendMessage("ai", data.answer);

            }


        } catch (error) {

            pendingMessage.remove();

            questionInput.value = question;

            showChatError(

                error.message ||

                "Unable to generate an answer. Please try again."

            );


            const remainingMessages =

                chatMessages.querySelectorAll(".chat-message");

            chatEmptyState.hidden = remainingMessages.length > 0;


        } finally {

            typingIndicator.hidden = true;

            setBusy(false);

            updateCharacterCount();

            resizeInput();

            scrollToBottom();

            questionInput.focus();

        }

    }


    /* Submit Question */

    chatForm.addEventListener("submit", function (event) {

        event.preventDefault();

        askQuestion();

    });


    /* Enter to Send */

    questionInput.addEventListener("keydown", function (event) {

        if (

            event.key === "Enter" &&

            !event.shiftKey &&

            !event.isComposing

        ) {

            event.preventDefault();

            askQuestion();

        }

    });


    questionInput.addEventListener("input", function () {

        updateCharacterCount();

        resizeInput();

    });


    /* Suggested Questions */

    document.querySelectorAll(".suggestion-button")

        .forEach(function (button) {

            button.addEventListener("click", function () {

                if (isBusy) {
                    return;
                }

                questionInput.value = button.dataset.question;

                updateCharacterCount();

                resizeInput();

                askQuestion();

            });

        });


    /* =====================================
       CLEAR CONVERSATION HISTORY
       ===================================== */

    clearHistoryButton.addEventListener("click", function () {

        if (!isBusy) {

            clearHistoryDialog.showModal();

        }

    });


    cancelClearHistory.addEventListener("click", function () {

        clearHistoryDialog.close();

    });


    confirmClearHistory.addEventListener("click", async function () {

        if (isBusy) {
            return;
        }

        clearHistoryDialog.close();

        hideChatError();

        setBusy(true);


        try {

            await sendJSON(clearUrl, {

                document_id: documentId

            });


            renderHistory([]);

            questionInput.value = "";

            updateCharacterCount();

            resizeInput();

            showToast("Conversation history cleared.");


        } catch (error) {

            showChatError(

                error.message ||

                "Unable to clear conversation history."

            );


        } finally {

            setBusy(false);

            questionInput.focus();

        }

    });


    /* =====================================
       COPY INDIVIDUAL AI RESPONSES
       ===================================== */

    chatMessages.addEventListener("click", async function (event) {

        const button = event.target.closest(
            ".copy-message-button"
        );

        if (!button) {
            return;
        }


        const message = button.closest(".message-body");

        const bubble = message.querySelector(".message-bubble");


        try {

            await navigator.clipboard.writeText(
                bubble.textContent.trim()
            );

            showToast("AI response copied.");


        } catch (error) {

            showToast(
                "Unable to copy. Please select and copy the text manually."
            );

        }

    });


    /* Initialize Chat State */

    updateCharacterCount();

    updateHistoryButton();

    resizeInput();

    scrollToBottom();

}


/* =========================================
   COPY EXTRACTED DOCUMENT TEXT
   ========================================= */

function initializeCopyText() {

    const copyButton = getElement("copyExtractedText");

    const extractedText = getElement("extractedText");

    if (!copyButton || !extractedText) {
        return;
    }


    copyButton.addEventListener("click", async function () {

        try {

            await navigator.clipboard.writeText(

                extractedText.textContent.trim()

            );

            showToast("Extracted document text copied.");


        } catch (error) {

            showToast(

                "Unable to copy. Please select and copy the text manually."

            );

        }

    });

}


/* =========================================
   MULTI-PAGE NAVIGATION ENHANCEMENTS
   ========================================= */

document.addEventListener("DOMContentLoaded", function () {

    initializePageNavigation();

});


function initializePageNavigation() {

    const navigationLinks = document.querySelectorAll(
        ".sidebar-nav a"
    );

    const sidebar = document.getElementById("sidebar");

    const overlay = document.getElementById(
        "sidebarOverlay"
    );

    const menuToggle = document.getElementById(
        "menuToggle"
    );


    /* Close mobile sidebar during navigation */

    navigationLinks.forEach(function (link) {

        link.addEventListener("click", function () {

            if (window.innerWidth <= 900) {

                if (sidebar) {
                    sidebar.classList.remove("open");
                }

                if (overlay) {
                    overlay.hidden = true;
                }

                if (menuToggle) {

                    menuToggle.setAttribute(
                        "aria-expanded",
                        "false"
                    );

                }

            }

        });

    });


    /* Identify the current active page */

    navigationLinks.forEach(function (link) {

        if (link.classList.contains("active")) {

            link.setAttribute("aria-current", "page");

        } else {

            link.removeAttribute("aria-current");

        }

    });


    /* Refresh restored pages to prevent stale history */

    window.addEventListener("pageshow", function (event) {

        if (event.persisted) {

            window.location.reload();

        }

    });

}


/* =========================================
   END OF MULTI-PAGE NAVIGATION ENHANCEMENTS
   ========================================= */
