# Study Buddy

Study Buddy is a multi-agent AI tutoring application that helps students learn from their own lecture materials. Users upload a PDF of lecture slides or notes, and the system retrieves relevant content, explains concepts in a guided lesson format, and generates practice quizzes based on the uploaded document.

This project was built as a CS494 Agentic AI group project and demonstrates how multiple agents can coordinate around a shared learning task:

- A routing agent decides which capability is most appropriate for a user request.
- A retrieval agent indexes and searches the uploaded lecture material.
- An explaining agent teaches the content in a structured, student-friendly way.
- A quiz agent generates questions and checks student answers.

## Team Members

- Manav Malik (manavmalik15)
- Aya Taje (ataje)

## Project Goals

The goal of Study Buddy is to turn static lecture PDFs into an interactive study experience. Instead of reading slides passively, a student can:

- upload class notes or slides,
- receive a guided explanation of the material,
- ask follow-up questions about the lesson,
- generate quizzes from the lecture content,
- check answers and receive feedback.

The system is designed to keep retrieval, explanation, and assessment as separate responsibilities, which makes the multi-agent design easier to understand and extend.

## Features

- PDF upload and text extraction
- Lecture chunking and vector-based retrieval with ChromaDB
- Guided lesson generation from retrieved lecture sections
- Follow-up question answering grounded in the uploaded material
- Quiz generation based on retrieved lecture context
- Automatic answer checking and feedback
- Routing agent for handling different study requests
- Streamlit interface for an interactive user experience

## Multi-Agent Architecture

### 1. Routing Agent

The routing agent is responsible for deciding what kind of help the user needs. It supports:

- study mode,
- practice mode,
- general requests through the "Other" flow.

For free-form requests, it can choose among several possible next agents, including explanation, quiz, retrieval, navigation, or clarification paths.

### 2. Retrieval Agent

The retrieval agent:

- extracts and chunks lecture text,
- generates embeddings using `sentence-transformers`,
- stores embeddings in ChromaDB,
- retrieves the most relevant chunks for explanations and quizzes.

This gives the other agents grounded context from the uploaded lecture instead of relying only on general model knowledge.

### 3. Explaining Agent

The explaining agent uses retrieved lecture content to:

- create a full lesson overview,
- break the lesson into readable sections,
- answer follow-up questions in a teacher-like tone.

### 4. Quiz Agent

The quiz agent uses retrieved lecture content to:

- generate short-answer and multiple-choice questions,
- reveal correct answers,
- evaluate student responses,
- return brief feedback and explanations.

## Tech Stack

- Python
- Streamlit
- OpenAI-compatible client library
- Hugging Face Router or another OpenAI-compatible LLM endpoint
- Sentence Transformers
- ChromaDB
- PyPDF

## Repository Structure

```text
.
├── app.py
├── README.md
├── requirements.txt
├── agents
│   ├── explaining_agent.py
│   ├── quiz_agent.py
│   └── routing_agent.py
├── llm
│   ├── __init__.py
│   └── service.py
└── rag
    └── retrieval_agent.py
```

## How It Works

1. The user opens the Streamlit app.
2. The user chooses Study, Practice, or Other.
3. A PDF lecture file is uploaded and indexed.
4. The retrieval agent chunks the text and stores vector embeddings.
5. The selected agent uses retrieved content to either:
   - explain the lesson,
   - answer a follow-up question,
   - generate a quiz.
6. The user interacts with the generated lesson or quiz through the interface.

## Installation

### Requirements

- Python 3.10 or newer recommended
- `pip`

### Setup

Clone the repository and install dependencies:

```bash
git clone <your-repository-url>
cd group-project-code-submission-team-3
pip install -r requirements.txt
```

## Environment Variables

Study Buddy uses an OpenAI-compatible chat completion endpoint.

Set the following environment variables before running the app:

```bash
export LLM_MODEL="meta-llama/Llama-3.1-8B-Instruct:cheapest"
export LLM_API_KEY="your_api_key_here"
export LLM_BASE_URL="https://router.huggingface.co/v1"
```

You may also use:

- `OPENAI_API_KEY` instead of `LLM_API_KEY`
- a local OpenAI-compatible endpoint such as Ollama by changing `LLM_BASE_URL`

Example for a local Ollama-compatible setup:

```bash
export LLM_MODEL="your-local-model-name"
export LLM_BASE_URL="http://localhost:11434/v1"
```

## Running the Project

Start the Streamlit app with:

```bash
streamlit run app.py
```

Then open the local URL shown in the terminal, usually:

```text
http://localhost:8501
```

## Using the Application

### Study Mode

- Upload a lecture PDF.
- The system retrieves the main content of the lecture.
- The explaining agent generates a structured lesson.
- Move section by section through the explanation.
- Ask follow-up questions about the material.

### Practice Mode

- Upload a lecture PDF.
- Generate a quiz from the lecture material or a chosen topic.
- Answer multiple-choice or short-answer questions.
- Receive feedback and reveal correct answers when needed.

### Other Mode

- Enter a natural-language request such as:
  - "Explain reinforcement learning more simply"
  - "Quiz me on reward models"
  - "Summarize this lecture"
- The routing agent decides which next step is most appropriate.

## Example Use Cases

- Reviewing lecture slides before an exam
- Turning dense course notes into a guided lesson
- Self-testing on important concepts and definitions
- Asking focused questions about a class handout

## Current Scope and Limitations

This submission includes a working multi-agent tutoring application, but there are still some limitations:

- The app currently works with PDF uploads only.
- Retrieval quality depends on the quality of extracted PDF text.
- Some router-selected paths are more fully implemented than others.
- The document library is session-based rather than a long-term storage system.
- The repository does not yet include a dedicated automated test suite.

## Why This Is a Multi-Agent System

This project is not a single prompt wrapped in a UI. It separates the tutoring workflow into agents with distinct responsibilities:

- routing for decision-making,
- retrieval for grounding,
- explanation for teaching,
- quiz generation and grading for assessment.

These agents share state through the application and coordinate to support a larger educational workflow, which is the central agentic design idea behind the project.

## Future Improvements

- Add persistent multi-document support
- Improve routing coverage for all agent branches
- Add stronger document navigation and summarization flows
- Add automated tests
- Support more file types beyond PDF
- Improve retrieval chunking and ranking quality

## Submission Notes

This repository contains the code for our final CS494 group project submission. The main deliverable is an interactive multi-agent study assistant that demonstrates:

- agent specialization,
- retrieval-augmented generation,
- agent routing,
- user-facing educational workflows in a complete application.

## License

This project was created for academic use as part of a university course submission.
