const summarizeBtn = document.getElementById("summarizeBtn");

const textInput = document.getElementById("textInput");

const summaryOutput = document.getElementById("summaryOutput");

const characterCount = document.getElementById("characterCount");

const generalModeBtn = document.getElementById("generalModeBtn");

const newsModeBtn = document.getElementById("newsModeBtn");

const pdfModeBtn = document.getElementById("pdfModeBtn");

const youtubeModeBtn = document.getElementById("youtubeModeBtn");

const researchModeBtn = document.getElementById("researchModeBtn");

const meetingModeBtn = document.getElementById("meetingModeBtn");

let currentMode = "general";

let selectedFile = null;


// ======================================================
// FORMAT AI SUMMARY
// ======================================================

function formatSummary(text) {

    text = text
        .replace(/\\n/g, "\n")
        .replace(/\\\*/g, "*")
        .replace(/\\-/g, "-")
        .trim();


    // Convert Markdown headings

    text = text.replace(
        /^#{1,6}\s(.+)$/gm,
        "<h4>$1</h4>"
    );


    // Convert bold Markdown

    text = text.replace(
        /\*\*(.*?)\*\*/g,
        "<strong>$1</strong>"
    );


    // Remove empty bullet lines

    text = text.replace(
        /^[ \t]*[-*][ \t]*$/gm,
        ""
    );


    // Convert - and * bullets

    text = text.replace(
        /^[ \t]*[-*][ \t]+(.+)$/gm,
        "<li>$1</li>"
    );


    // Wrap bullet points

    text = text.replace(
        /((?:<li>.*?<\/li>\s*)+)/gs,
        "<ul>$1</ul>"
    );


    // Paragraph spacing

    text = text.replace(
        /\n\s*\n/g,
        "<br><br>"
    );


    // Remaining line breaks

    text = text.replace(
        /\n/g,
        "<br>"
    );


    return text;
}


// ======================================================
// SET ACTIVE BUTTON
// ======================================================

function setActiveButton(activeButton) {

    const buttons = [
        generalModeBtn,
        newsModeBtn,
        pdfModeBtn,
        youtubeModeBtn,
        researchModeBtn,
        meetingModeBtn
    ];


    buttons.forEach(button => {

        if (button) {
            button.classList.remove("active");
        }

    });


    activeButton.classList.add("active");
}


// ======================================================
// RESET SUMMARY
// ======================================================

function resetSummary(message, instruction) {

    summaryOutput.innerHTML = `
        <div class="empty-state">
            <div class="empty-icon">✦</div>
            <p>${message}</p>
            <span>${instruction}</span>
        </div>
    `;
}


// ======================================================
// GENERAL TEXT MODE
// ======================================================

generalModeBtn.addEventListener("click", () => {

    currentMode = "general";

    selectedFile = null;

    setActiveButton(generalModeBtn);


    document.querySelector(".mode-header h2").textContent =
        "General Text";


    document.querySelector(".mode-header p").textContent =
        "Paste your text below and let AI create a concise summary.";


    document.querySelector(".card-header h3").textContent =
        "Enter your text";


    document.querySelector(".card-header p").textContent =
        "Paste the content you want to summarize.";


    document.querySelector(".input-type").textContent =
        "TEXT";


    textInput.style.display = "block";


    textInput.placeholder =
        "Paste your text here...";


    textInput.value = "";


    characterCount.textContent =
        "0 characters";


    resetSummary(
        "Your summary will appear here.",
        "Enter some text above and click Summarize."
    );
});


// ======================================================
// NEWS ARTICLE MODE
// ======================================================

newsModeBtn.addEventListener("click", () => {

    currentMode = "news";

    selectedFile = null;

    setActiveButton(newsModeBtn);


    document.querySelector(".mode-header h2").textContent =
        "News Article";


    document.querySelector(".mode-header p").textContent =
        "Enter a news article URL and let AI create a concise summary.";


    document.querySelector(".card-header h3").textContent =
        "Enter article URL";


    document.querySelector(".card-header p").textContent =
        "Paste the URL of the news article you want to summarize.";


    document.querySelector(".input-type").textContent =
        "URL";


    textInput.style.display = "block";


    textInput.placeholder =
        "https://example.com/news-article";


    textInput.value = "";


    characterCount.textContent =
        "0 characters";


    resetSummary(
        "Your news summary will appear here.",
        "Enter a news article URL and click Summarize."
    );
});


// ======================================================
// PDF MODE
// ======================================================

pdfModeBtn.addEventListener("click", () => {

    currentMode = "pdf";

    selectedFile = null;

    setActiveButton(pdfModeBtn);


    document.querySelector(".mode-header h2").textContent =
        "PDF Document";


    document.querySelector(".mode-header p").textContent =
        "Upload a PDF document and let AI summarize its contents.";


    document.querySelector(".card-header h3").textContent =
        "Upload PDF";


    document.querySelector(".card-header p").textContent =
        "Choose the PDF document you want to summarize.";


    document.querySelector(".input-type").textContent =
        "PDF";


    textInput.style.display = "none";


    characterCount.textContent =
        "No file selected";


    resetSummary(
        "Upload a PDF document.",
        "Choose a PDF file and click Summarize."
    );


    createFileInput(
        "application/pdf",
        ".pdf"
    );
});


// ======================================================
// YOUTUBE MODE
// ======================================================

youtubeModeBtn.addEventListener("click", () => {

    currentMode = "youtube";

    selectedFile = null;

    setActiveButton(youtubeModeBtn);


    document.querySelector(".mode-header h2").textContent =
        "YouTube Video";


    document.querySelector(".mode-header p").textContent =
        "Enter a YouTube URL and let AI summarize the video transcript.";


    document.querySelector(".card-header h3").textContent =
        "Enter YouTube URL";


    document.querySelector(".card-header p").textContent =
        "Paste the URL of the YouTube video you want to summarize.";


    document.querySelector(".input-type").textContent =
        "YOUTUBE";


    textInput.style.display = "block";


    textInput.placeholder =
        "https://www.youtube.com/watch?v=...";


    textInput.value = "";


    characterCount.textContent =
        "0 characters";


    resetSummary(
        "Your YouTube summary will appear here.",
        "Enter a YouTube URL and click Summarize."
    );
});


// ======================================================
// RESEARCH PAPER MODE
// ======================================================

researchModeBtn.addEventListener("click", () => {

    currentMode = "research";

    selectedFile = null;

    setActiveButton(researchModeBtn);


    document.querySelector(".mode-header h2").textContent =
        "Research Paper";


    document.querySelector(".mode-header p").textContent =
        "Upload a research paper and get a structured academic summary.";


    document.querySelector(".card-header h3").textContent =
        "Upload Research Paper";


    document.querySelector(".card-header p").textContent =
        "Choose a PDF research paper to analyze.";


    document.querySelector(".input-type").textContent =
        "PDF";


    textInput.style.display = "none";


    characterCount.textContent =
        "No file selected";


    resetSummary(
        "Upload a research paper.",
        "Choose a PDF research paper and click Summarize."
    );


    createFileInput(
        "application/pdf",
        ".pdf"
    );
});


// ======================================================
// MEETING TRANSCRIPT MODE
// ======================================================

meetingModeBtn.addEventListener("click", () => {

    currentMode = "meeting";

    selectedFile = null;

    setActiveButton(meetingModeBtn);


    document.querySelector(".mode-header h2").textContent =
        "Meeting Transcript";


    document.querySelector(".mode-header p").textContent =
        "Paste a meeting transcript and get the important discussion points.";


    document.querySelector(".card-header h3").textContent =
        "Enter Meeting Transcript";


    document.querySelector(".card-header p").textContent =
        "Paste the transcript from your meeting.";


    document.querySelector(".input-type").textContent =
        "TRANSCRIPT";


    textInput.style.display = "block";


    textInput.placeholder =
        "Paste your meeting transcript here...";


    textInput.value = "";


    characterCount.textContent =
        "0 characters";


    resetSummary(
        "Your meeting summary will appear here.",
        "Paste a meeting transcript and click Summarize."
    );
});


// ======================================================
// CREATE FILE INPUT
// ======================================================

function createFileInput(accept, extension) {

    let existingInput =
        document.getElementById("fileInput");


    if (existingInput) {
        existingInput.remove();
    }


    const fileInput =
        document.createElement("input");


    fileInput.type = "file";

    fileInput.id = "fileInput";

    fileInput.accept = accept;

    fileInput.style.display = "block";

    fileInput.style.marginTop = "15px";

    fileInput.style.width = "100%";


    fileInput.addEventListener("change", () => {

        if (fileInput.files.length > 0) {

            selectedFile =
                fileInput.files[0];


            characterCount.textContent =
                selectedFile.name;
        }

    });


    textInput.parentNode.insertBefore(
        fileInput,
        textInput
    );
}


// ======================================================
// CHARACTER COUNTER
// ======================================================

textInput.addEventListener("input", () => {

    const count =
        textInput.value.length;


    characterCount.textContent =
        `${count} characters`;
});


// ======================================================
// SUMMARIZE BUTTON
// ======================================================

summarizeBtn.addEventListener("click", async () => {


    // ==================================================
    // PDF
    // ==================================================

    if (currentMode === "pdf") {

        if (!selectedFile) {

            summaryOutput.textContent =
                "Please select a PDF file first.";

            return;
        }


        await summarizePDF();

        return;
    }


    // ==================================================
    // RESEARCH PAPER
    // ==================================================

    if (currentMode === "research") {

        if (!selectedFile) {

            summaryOutput.textContent =
                "Please select a research paper PDF first.";

            return;
        }


        await summarizeResearchPaper();

        return;
    }


    // ==================================================
    // TEXT / URL MODES
    // ==================================================

    const text =
        textInput.value.trim();


    if (!text) {

        summaryOutput.textContent =
            currentMode === "news"
                ? "Please enter a news article URL first."
                : currentMode === "youtube"
                    ? "Please enter a YouTube URL first."
                    : currentMode === "meeting"
                        ? "Please enter a meeting transcript first."
                        : "Please enter some text first.";

        return;
    }


    summaryOutput.innerHTML = `
        <div class="empty-state">
            <div class="empty-icon">✦</div>
            <p>Generating summary...</p>
            <span>
                Please wait while Qwen processes your content.
            </span>
        </div>
    `;


    try {

        let response;


        // ==================================================
        // GENERAL TEXT
        // ==================================================

        if (currentMode === "general") {

            response = await fetch(
                "http://127.0.0.1:8000/summarize?text=" +
                encodeURIComponent(text),
                {
                    method: "POST"
                }
            );
        }


        // ==================================================
        // NEWS
        // ==================================================

        else if (currentMode === "news") {

            response = await fetch(
                "http://127.0.0.1:8000/summarize-news?url=" +
                encodeURIComponent(text),
                {
                    method: "POST"
                }
            );
        }


        // ==================================================
        // YOUTUBE
        // ==================================================

        else if (currentMode === "youtube") {

            response = await fetch(
                "http://127.0.0.1:8000/summarize-youtube?url=" +
                encodeURIComponent(text),
                {
                    method: "POST"
                }
            );
        }


        // ==================================================
        // MEETING
        // ==================================================

        else if (currentMode === "meeting") {

            response = await fetch(
                "http://127.0.0.1:8000/summarize-meeting?text=" +
                encodeURIComponent(text),
                {
                    method: "POST"
                }
            );
        }


        // ==================================================
        // UNKNOWN MODE
        // ==================================================

        else {

            throw new Error(
                "Unknown summarization mode."
            );
        }


        // ==================================================
        // CHECK RESPONSE
        // ==================================================

        if (!response.ok) {

            throw new Error(
                `Backend returned HTTP ${response.status}`
            );
        }


        // ==================================================
        // GET JSON
        // ==================================================

        const data =
            await response.json();


        // ==================================================
        // DISPLAY RESULT
        // ==================================================

        if (data.success) {

            summaryOutput.innerHTML =
                formatSummary(data.summary);
        }

        else {

            summaryOutput.textContent =
                "Error: " +
                (
                    data.error ||
                    "Unknown error occurred."
                );
        }

    }

    catch (error) {

        console.error(
            "Summarization error:",
            error
        );


        summaryOutput.textContent =
            "Could not connect to the backend. " +
            "Please make sure the FastAPI server is running.";
    }
});


// ======================================================
// PDF SUMMARIZATION
// ======================================================

async function summarizePDF() {

    summaryOutput.innerHTML = `
        <div class="empty-state">
            <div class="empty-icon">✦</div>
            <p>Processing PDF...</p>
            <span>
                Extracting text and generating your summary.
            </span>
        </div>
    `;


    const formData =
        new FormData();


    formData.append(
        "file",
        selectedFile
    );


    try {

        const response =
            await fetch(
                "http://127.0.0.1:8000/summarize-pdf",
                {
                    method: "POST",
                    body: formData
                }
            );


        if (!response.ok) {

            throw new Error(
                `Backend returned HTTP ${response.status}`
            );
        }


        const data =
            await response.json();


        if (data.success) {

            summaryOutput.innerHTML =
                formatSummary(data.summary);
        }

        else {

            summaryOutput.textContent =
                "Error: " +
                (
                    data.error ||
                    "Could not summarize PDF."
                );
        }

    }

    catch (error) {

        console.error(error);


        summaryOutput.textContent =
            "Could not connect to the backend. " +
            "Please make sure the FastAPI server is running.";
    }
}


// ======================================================
// RESEARCH PAPER SUMMARIZATION
// ======================================================

async function summarizeResearchPaper() {

    summaryOutput.innerHTML = `
        <div class="empty-state">
            <div class="empty-icon">✦</div>
            <p>Analyzing research paper...</p>
            <span>
                Extracting academic content and generating a structured summary.
            </span>
        </div>
    `;


    const formData =
        new FormData();


    formData.append(
        "file",
        selectedFile
    );


    try {

        const response =
            await fetch(
                "http://127.0.0.1:8000/summarize-research",
                {
                    method: "POST",
                    body: formData
                }
            );


        if (!response.ok) {

            throw new Error(
                `Backend returned HTTP ${response.status}`
            );
        }


        const data =
            await response.json();


        if (data.success) {

            summaryOutput.innerHTML =
                formatSummary(data.summary);
        }

        else {

            summaryOutput.textContent =
                "Error: " +
                (
                    data.error ||
                    "Could not summarize research paper."
                );
        }

    }

    catch (error) {

        console.error(error);


        summaryOutput.textContent =
            "Could not connect to the backend. " +
            "Please make sure the FastAPI server is running.";
    }
}