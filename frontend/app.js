
const form = document.getElementById("reportForm");
const result = document.getElementById("result");
const photo = document.getElementById("photo");
const preview = document.getElementById("preview");
const submitBtn = document.getElementById("submitBtn");

photo.addEventListener("change", () => {
    preview.innerHTML = "";

    const file = photo.files[0];

    if (file) {
        const image = document.createElement("img");
        image.src = URL.createObjectURL(file);
        image.alt = "Selected item";
        preview.appendChild(image);
    }
});

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    result.innerHTML = "<p>🤖 AI is analyzing your image...</p>";
    submitBtn.disabled = true;
    submitBtn.textContent = "Analyzing...";

    try {
        const formData = new FormData(form);

        const response = await fetch("/report", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Something went wrong");
        }

        result.innerHTML = `
            <div class="match">
                <h2>✅ Report Submitted!</h2>
                <h3>AI Recognition Results</h3>
                <p><b>Item:</b> ${escapeHTML(data.features.item_name)}</p>
                <p><b>Category:</b> ${escapeHTML(data.features.category)}</p>
                <p><b>Color:</b> ${escapeHTML(data.features.color)}</p>
                <p><b>Brand:</b> ${escapeHTML(data.features.brand)}</p>
                <p><b>Description:</b> ${escapeHTML(data.features.description)}</p>
                <h3>Possible Matches</h3>
                <div id="matches"></div>
            </div>
        `;

        const matchesBox = document.getElementById("matches");

        if (data.matches.length === 0) {
            matchesBox.textContent =
                "No possible matches yet. Your report has been saved.";
        } else {
            data.matches.forEach(match => {
                const card = document.createElement("div");
                card.className = "match";

                const heading = document.createElement("h3");
                heading.textContent =
                    `Possible match: ${match.similarity}%`;

                const image = document.createElement("img");
                image.src = match.image;
                image.alt = "Possible matching item";

                const note = document.createElement("p");
                note.textContent =
                    "Please verify the item's unique features before arranging its return.";

                card.append(heading, image, note);
                matchesBox.appendChild(card);
            });
        }

        form.reset();
        preview.innerHTML = "";

    } catch (error) {
        result.textContent = "❌ " + error.message;
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Analyze & Find Match";
    }
});

function escapeHTML(value) {
    const div = document.createElement("div");
    div.textContent = String(value ?? "");
    return div.innerHTML;
}
function setReportType(type) {
    document.getElementById("itemType").value = type;
}