
// Get HTML elements

const english = document.getElementById("english");
const konkani = document.getElementById("konkani");
const charCount = document.getElementById("charCount");
const status = document.getElementById("status");

const translateBtn = document.getElementById("translateBtn");
const clearBtn = document.getElementById("clearBtn");
const copyBtn = document.getElementById("copyBtn");

const feedback = document.getElementById("feedback");
const correctBtn = document.getElementById("correctBtn");
const incorrectBtn = document.getElementById("incorrectBtn");
const correctionForm = document.getElementById("correctionForm");


// Character counter

english.addEventListener("input", () => {

    charCount.textContent = `${english.value.length} / 500`;

    konkani.value = "";
    feedback.hidden = true;
    correctionForm.hidden = true;
    status.textContent = "";

});


// Translate button

translateBtn.addEventListener("click", translateText);


async function translateText() {

    const text = english.value.trim();

    if (!text) {

        status.textContent = "Please enter English text.";
        return;

    }

    translateBtn.disabled = true;
    english.disabled = true;
    clearBtn.disabled = true;

    translateBtn.textContent = "Translating...";
    status.textContent = "Generating translation...";

    konkani.value = "";
    feedback.hidden = true;
    correctionForm.hidden = true;

    try {

        const response = await fetch("/translate", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                text: text
            })

        });

        const data = await response.json();

        if (!response.ok) {

            throw new Error(data.error || "Translation failed");

        }

        konkani.value = data.konkani;

        status.textContent =
            `Translated in ${data.translation_time} seconds`;

        feedback.hidden = false;

    } catch (error) {

        status.textContent = error.message;

    } finally {

        translateBtn.disabled = false;
        english.disabled = false;
        clearBtn.disabled = false;

        translateBtn.textContent = "Translate";

    }

}


// Clear button

clearBtn.addEventListener("click", () => {

    english.value = "";
    konkani.value = "";

    charCount.textContent = "0 / 500";
    status.textContent = "";

    feedback.hidden = true;
    correctionForm.hidden = true;

    english.focus();

});


// Copy button

copyBtn.addEventListener("click", async () => {

    if (!konkani.value) {
        return;
    }

    try {

        await navigator.clipboard.writeText(konkani.value);

        copyBtn.textContent = "Copied!";

        setTimeout(() => {

            copyBtn.textContent = "Copy";

        }, 1500);

    } catch (error) {

        status.textContent = "Unable to copy translation.";

    }

});



const submitCorrection = document.getElementById("submitCorrection");

correctBtn.addEventListener("click", () => {
    saveFeedback(1);
});

incorrectBtn.addEventListener("click", () => {
    correctionForm.hidden = false;
    document.getElementById("romanCorrection").focus();
});

submitCorrection.addEventListener("click", () => {
    saveFeedback(0);
});

async function saveFeedback(isCorrect) {

    const roman = isCorrect === 0
        ? document.getElementById("romanCorrection").value.trim()
        : "";

    const devanagari = isCorrect === 0
        ? document.getElementById("devanagariCorrection").value.trim()
        : "";

    const errorType = isCorrect === 0
        ? document.getElementById("errorType").value
        : "";

    if (!english.value.trim() || !konkani.value.trim()) {
        status.textContent = "Generate a translation first.";
        return;
    }

    if (isCorrect === 0 && !roman && !devanagari) {
        status.textContent = "Please enter a correction.";
        return;
    }

    const feedbackData = {
        english: english.value.trim(),
        predicted_konkani: konkani.value.trim(),
        is_correct: isCorrect,
        corrected_roman: roman,
        corrected_devanagari: devanagari,
        error_type: errorType
    };

    correctBtn.disabled = true;
    incorrectBtn.disabled = true;
    submitCorrection.disabled = true;
    english.disabled = true;
    translateBtn.disabled = true;
    clearBtn.disabled = true;

    try {

        const response = await fetch("/feedback", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(feedbackData)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to save feedback");
        }

        status.textContent = "Thank you! Feedback saved successfully.";

        feedback.hidden = true;
        correctionForm.hidden = true;

        document.getElementById("romanCorrection").value = "";
        document.getElementById("devanagariCorrection").value = "";
        document.getElementById("errorType").selectedIndex = 0;

    } catch (error) {

        status.textContent = error.message;

    } finally {

        correctBtn.disabled = false;
        incorrectBtn.disabled = false;
        submitCorrection.disabled = false;
        english.disabled = false;
        translateBtn.disabled = false;
        clearBtn.disabled = false;

    }
}