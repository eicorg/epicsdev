# Contributing to epicsdev

Thank you for checking out our contribution guide! While `epicsdev` has served over 17,000 package downloads this year, we want to transition it from a solo project to a community-driven toolkit. 

Whether you are a control engineer, a physicist, an automation specialist, or an open-source enthusiast, your insights can help optimize how laboratories interface with EPICS PVAccess servers.

---

## 💡 Ways to Get Involved

You don’t have to be a core Python developer to make a massive impact here. We value all forms of contribution:

### 1. Share Your Device Definitions (High Impact)
Have you used `epicsdev` to map an instrument manual, an ADC, or a camera to a PVAccess server? 
* **Submit it!** Sharing your configuration dictionary or layout helper in our `examples/` or a new `contrib/` directory prevents another lab from having to reinvent the wheel.

### 2. Improve Simulation Scripts & Tools
If you use scripts like `multiadc` or `imagegen` for dry-running control loops, help us make them better:
* Expand simulation options (e.g., adding noise profiles, signal drifts, or random wave selectors).
* Optimize performance for high-frequency simulated arrays.

### 3. Polish Docs & Examples
* Fix typos or improve explanations in the inline docstrings.
* Add minimal working examples for specific hardware communication interfaces.

---

## 🛠️ Local Development Setup

We use **`uv`** for fast, reliable dependency management and workspace workflows. Make sure you have `uv` installed on your machine.

1. **Fork and Clone the Repo:**
   ```bash
   git clone https://github.com
   cd epicsdev
   ```

2. **Sync the Project Dependencies:**
   `uv` will automatically create a virtual environment (`.venv`) and install all project and development dependencies in an editable state:
   ```bash
   uv sync --all-extras
   ```

3. **Verify Everything Works:**
   Run the test suite inside the environment managed by `uv` to ensure your local baseline matches production:
   ```bash
   uv run pytest
   ```

---

## 🚀 Submitting a Pull Request (PR)

1. **Branch off `main`:** Keep your feature branch descriptive (e.g., `feature/add-noise-to-adc`).
2. **Write Clean Code:** Follow standard Python formatting styles. Include a quick unit test under `tests/` if you are modifying core application logic.
3. **Commit & Push:** Keep your commit messages brief and explicit (e.g., `fix: resolve channel memory leak on rapid reconnect`).
4. **Open the PR:** Submit it against our `main` branch. Don't worry if it isn't perfect—we can refine it together!

If you have an idea but don't know how to implement it, simply open a **GitHub Issue** labeled `discussion` or `feature request` so we can collaborate on a plan.
