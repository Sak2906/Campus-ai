(() => {
  const API_BASE = ""; // same origin when served by FastAPI (/app)

  const form = document.getElementById("ask-form");
  const modeEl = document.getElementById("mode");
  const contextEl = document.getElementById("context");
  const questionEl = document.getElementById("question");
  const outputEl = document.getElementById("output") || document.getElementById("response");
  const submitBtn =
    document.getElementById("ask-btn") || form?.querySelector('button[type="submit"]');
  const clearBtn = document.getElementById("clear-btn");

  const sectionToMode = {
    "qa-workspace": "qa",
    "math-solver": "math",
    "notes-summary": "notes",
  };

  async function submitCampusAI(event) {
    if (event) event.preventDefault();

    const mode = (modeEl?.value || "qa").toLowerCase();
    const context = contextEl ? contextEl.value.trim() : "";
    const question = questionEl ? questionEl.value.trim() : "";

    if (!question && mode !== "notes") {
      if (outputEl) outputEl.textContent = "Please enter a question or math expression.";
      return;
    }

    if (outputEl) outputEl.textContent = "Waiting...";
    if (submitBtn) submitBtn.disabled = true;

    try {
      const res = await fetch(`${API_BASE}/api/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, mode, context }),
      });

      const rawText = await res.text();
      let data = {};
      try {
        data = rawText ? JSON.parse(rawText) : {};
      } catch {
        throw new Error(`Non-JSON response (${res.status}): ${rawText.slice(0, 120)}`);
      }

      if (!res.ok) {
        throw new Error(data.detail || `HTTP ${res.status}`);
      }

      const answer = data.answer ?? data.reply ?? data.response ?? JSON.stringify(data, null, 2);
      if (outputEl) outputEl.textContent = answer || "No answer returned.";
    } catch (err) {
      if (outputEl) outputEl.textContent = `Error: ${err.message}`;
    } finally {
      if (submitBtn) submitBtn.disabled = false;
    }
  }

  if (form) {
    form.addEventListener("submit", submitCampusAI);
  } else if (submitBtn) {
    submitBtn.addEventListener("click", submitCampusAI);
  }

  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      if (contextEl) contextEl.value = "";
      if (questionEl) questionEl.value = "";
      if (outputEl) outputEl.textContent = "";
    });
  }

  document.querySelectorAll("[data-section]").forEach((navItem) => {
    navItem.addEventListener("click", () => {
      const section = navItem.getAttribute("data-section");
      const mappedMode = sectionToMode[section];
      if (mappedMode && modeEl) {
        modeEl.value = mappedMode;
        modeEl.dispatchEvent(new Event("change"));
      }
    });
  });

  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      submitCampusAI(e);
    }
  });
})();