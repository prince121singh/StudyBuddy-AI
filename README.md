# 📚 StudyBuddy AI

> An AI-powered study companion that transforms your PDF study material into smart summaries, interactive quizzes, and intelligent flashcards.

StudyBuddy AI helps students study smarter by turning long and difficult study material into an interactive learning experience.

Upload your notes, lecture slides, or textbook PDF and let AI generate useful revision material automatically.

---

## 🚀 Live Demo

🔗 **Coming Soon**

The application will be deployed using Streamlit Community Cloud.

---

## ✨ Features

### 📄 Smart Notes

Upload a PDF and extract readable study content directly inside the application.

- PDF text extraction
- Clean document preview
- Word count
- Character count
- Line count
- Large-document handling

---

### 📝 AI Study Summary

Convert lengthy study material into a concise exam-friendly summary.

The AI summary:

- Uses simple student-friendly language
- Keeps important concepts
- Includes definitions and key points
- Removes unnecessary repetition
- Uses headings and bullet points
- Focuses on exam revision
- Avoids adding information outside the uploaded notes

---

### 🧠 AI Quiz Generator

Generate interactive multiple-choice quizzes directly from your study material.

#### Quiz customization

- 5, 10, or 15 questions
- Easy difficulty
- Medium difficulty
- Hard difficulty

#### Quiz features

- Four options per question
- Automatic answer validation
- Progress tracking
- Score calculation
- Percentage calculation
- Attempt tracking
- Answer review
- Performance feedback
- Retake quiz option

---

### 🃏 AI Flashcards

Transform important concepts into intelligent revision cards.

#### Flashcard customization

- 5–20 cards
- Easy
- Medium
- Hard

#### Flashcard features

- Question and answer format
- Definition cards
- Concept cards
- Comparison cards
- Application cards
- Reasoning cards
- Fact cards
- Previous / Next navigation
- Shuffle cards
- Show answer interaction
- Progress tracking
- JSON download

---

### 📊 Study Session Tracking

StudyBuddy AI tracks useful session-level statistics such as:

- Quizzes taken
- Best quiz score
- Flashcards reviewed

---

### 🎨 Modern UI

The application includes a clean student-focused interface with:

- Dark mode
- Light/parchment mode
- Responsive layout
- Modern cards
- Interactive tabs
- Progress indicators
- Session statistics
- Professional dashboard styling

---

## 🤖 AI Architecture

StudyBuddy AI uses Google's Gemini API for AI-powered generation.

The application follows a shared Gemini client architecture so that the Summary, Quiz, and Flashcard modules use the same configured client and model.

```text
                    ┌──────────────────┐
                    │   StudyBuddy AI   │
                    └────────┬─────────┘
                             │
                        Upload PDF
                             │
                             ▼
                    ┌──────────────────┐
                    │   PDF Reader     │
                    └────────┬─────────┘
                             │
                       Extracted Text
                             │
              ┌──────────────┼──────────────┐
              │              │              │
              ▼              ▼              ▼
         AI Summary      AI Quiz       AI Flashcards
              │              │              │
              ▼              ▼              ▼
          Revision       Practice       Memorization