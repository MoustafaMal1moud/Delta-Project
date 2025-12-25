# Contributing to Delta

We welcome contributions to the Delta Project! Whether you're fixing bugs, adding new AI models, or enhancing the simulation, your help is appreciated.

## Development Setup

1.  **Clone the Repo**:

    ```bash
    git clone https://github.com/your-org/delta-project.git
    cd SRA
    ```

2.  **Virtual Environment**:

    ```bash
    python -m venv venv
    source venv/bin/activate  # or venv\Scripts\activate on Windows
    ```

3.  **Install Dependencies**:

    ```bash
    pip install -r requirements.txt
    ```

4.  **Preflight Check**:
    Run the pre-flight verification to ensure your environment is ready.
    ```bash
    python preflight_check.py
    ```

## Development Workflow

1.  **Branching**: Create a feature branch (`git checkout -b feature/new-ai-model`).
2.  **Coding Standards**:
    - Follow PEP 8.
    - Use type hints (`typing` module).
    - Document public methods with docstrings.
3.  **Testing**:
    - Write unit tests in `tests/`.
    - Run tests: `pytest`.
    - Ensure all tests pass before committing.

## Adding a New AI Server

To add a new AI model (e.g., LSTM):

1.  Create a new class in `src/ai_server.py` inheriting from `AIServerBase`.
2.  Implement `_init_model`, `train`, and `predict`.
3.  Update `src/config.py` to register the new server.
4.  Update `src/main_server.py` to maximize the `ai_servers` list.

## Reporting Issues

Please use the GitHub Issues tracker to report bugs. Include:

- Steps to reproduce.
- Expected vs actual behavior.
- Logs (`logs/system.log`).
