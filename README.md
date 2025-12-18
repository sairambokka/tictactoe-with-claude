# Tic-Tac-Toe with Claude

A simple AI agent powered by Claude (Anthropic) that plays Tic-Tac-Toe against you in a browser.

## Description

This project demonstrates how to use LangChain, Anthropic's Claude model, and Playwright to create an agent that can interact with a web-based game. The agent uses "computer use" capabilities to view the screen and control the mouse to play Tic-Tac-Toe.

It also features a memory system where the agent reviews past games and saves learnings to improve its strategy over time.

## Prerequisites

-   Python 3.8+
-   An Anthropic API Key with access to Claude 3.5 Sonnet or Haiku (specifically `claude-haiku-4-5-20251001` as configured, though you can change this).

## Installation

1.  **Clone the repository:**

    ```bash
    git clone <repository_url>
    cd <repository_name>
    ```

2.  **Install dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

3.  **Install Playwright browsers:**

    ```bash
    playwright install
    ```

## Configuration

1.  Create a `.env` file in the root directory of the project.
2.  Add your Anthropic API key:

    ```env
    ANTHROPIC_API_KEY=your_api_key_here
    ```

## Usage

Run the agent with:

```bash
python src/index.py
```

The script will:
1.  Launch a Chromium browser (non-headless) and navigate to `https://tic-tac-toe.bromann.dev/`.
2.  Review its past memories.
3.  Start playing the game as 'X' (you play as 'O').
4.  Interact with the game board using mouse clicks.
5.  Detect when the game ends.
6.  Save its learnings to memory.

## How it Works

-   **LangChain**: Orchestrates the interaction between the code and the LLM.
-   **Anthropic Claude**: The brain of the agent. It receives screenshots of the browser and decides where to click.
-   **Playwright**: Handles browser automation (navigating, clicking, taking screenshots).
-   **Memory**: The agent reads and writes files to persist information about its strategy.
