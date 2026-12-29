# Zyra AI Assistant

## Project Overview

Zyra AI Assistant is a web-based conversational chatbot developed using Python and Gradio, with Google's Gemini model providing the AI responses. The project brings together a chat interface, Gemini API integration, and separate conversation sessions in one application.

## Features

- AI-generated responses powered by Google Gemini.
- Chat interface built with Gradio.
- Ability to create new conversations.
- Separate conversation histories for individual chats.
- Custom dark navy and purple interface styling.

## Technologies Used

- **Python** – application logic and message handling.
- **Gradio** – web-based user interface.
- **Google Gemini API** – generates the chatbot responses.
- **Google Gen AI SDK** – connects the Python application to Gemini.
- **CSS** – custom interface styling.
- **Google Colab** – development environment used during implementation.

## Development Summary

The project was developed in Google Colab using Python. A conversational interface was created with Gradio, and Google's Gemini API was integrated through the Google Gen AI SDK to generate responses.

Message handling was implemented to send user prompts to Gemini and display the generated responses in the chat interface. Conversation history was maintained separately for each chat session, and a new-chat feature was added so that a new conversation starts independently of previous chats.

The interface was customized with CSS to create a dark navy and purple visual theme. The application code and dependency list were then organized into standalone files to prepare the project for deployment.

## Project Structure

```text
AI-Chat-Assistant-Gemini/
├── AI_Chat_Application.ipynb   # Original development notebook
├── app.py                      # Standalone Gradio application
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

## Setup and Execution

The standalone application is defined in `app.py`, and its Python dependencies are listed in `requirements.txt`. The application uses the `GEMINI_API_KEY` environment variable to authenticate with Google's Gemini API.

To run the application in a Python environment, install the listed dependencies and launch `app.py`. A valid Gemini API key must be configured in the environment before the application starts.

## Deployment Preparation

The standalone application files were organized for deployment on a hosting platform that supports Gradio applications. The Gemini API key should be configured through the platform's secret or environment-variable settings rather than being included in the source code.

## API Key Security

The Gemini API key is not intended to be stored in the source code or committed to the repository. Keep API credentials private and configure them as environment variables or deployment secrets.
