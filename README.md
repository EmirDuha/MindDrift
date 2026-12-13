# 🏎️ MindDrift: Generative 3D Guessing Game

**MindDrift** is a browser-based 3D game that combines arcade driving with **generative AI**. You think of an object, answer the AI's questions by driving through lanes, and at the end the AI guesses your object and **writes the Three.js code to render it in 3D, live**.

<!-- Add a short gameplay GIF here, e.g.: ![MindDrift gameplay](docs/demo.gif) -->

> **Team project.** I built the **entire frontend**: the 3D world, driving and camera, game flow, UI, audio and the connection to the backend. The backend (FastAPI, Gemini integration, SQLite cache) was built by my teammates. Details in [My Role](#-my-role).

> The game's interface and questions are in Turkish.

---

## 🎮 How to Play

1. Think of an object and press **OYNA** (Play).
2. The car drives forward on its own. Before each question there are three lanes, and the lane you pass through is your answer:

   | Lane | Answer | Key |
   |---|---|---|
   | Left | **No** | `A` / `←` |
   | Center | **Partly** | stay in lane |
   | Right | **Yes** | `D` / `→` |

3. After 15 questions, the AI guesses your object and **draws it from scratch with Three.js code**.
4. On the result screen:
   - **👁️ View in 3D:** opens the AI-generated 3D scene in a new tab.
   - **✅ Correct:** the guess is saved. If the same answers come up again, the result is shown instantly without asking the AI.
   - **❌ Wrong – 5 More Questions:** the AI generates 5 new questions based on your answers, and the road extends.

---

## 🙋 My Role

I designed and wrote everything in the `frontend/` folder:

- **3D world (Three.js):** lane-based road, fog, a shadow-casting sun light that follows the car, and a road that extends itself when new questions are added
- **Question signs and lane walls:** text drawn on canvas and turned into textures, with automatic line wrapping for long questions
- **Car and controls:** low-poly GLB car model, smooth lane switching with keyboard input
- **Camera:** a chase camera that smoothly follows the car
- **Game logic:** detecting which lane the car passes each question in, tracking progress, and handling the "5 more questions" flow
- **UI:** start, loading and result screens, and the overlay that opens the AI-generated 3D scene
- **Audio:** background music, answer, "thinking" and win sound effects
- **API client:** all communication between the game and the FastAPI backend

---

## ✨ Features

- **3D driving:** lane-based road, question signs and a low-poly car built with Three.js
- **AI guessing:** Google Gemini guesses the object from your answers
- **Live code generation:** the AI writes a working Three.js scene for its guess
- **Dynamic questions:** if the guess is wrong, the AI generates new, more specific questions
- **Caching:** confirmed guesses are stored in SQLite, so the same answers don't call the AI again
- **Sound and music:** background music plus answer, thinking and win effects

---

## 🛠️ Setup

**Requirements**

- [Python 3.10+](https://www.python.org/downloads/)
- A **Google Gemini API key**, available for free from [Google AI Studio](https://aistudio.google.com/apikey)
- A modern browser (Chrome, Edge, Firefox). Three.js loads from a CDN, so an internet connection is required.

**1. Clone the project**

```
git clone https://github.com/EmirDuha/MindDrift.git
cd MindDrift/backend
```

**2. Create a virtual environment and install packages**

```
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
```

**3. Add your API key**

Copy `backend/.env.example` to `backend/.env` and add your key:

```
GEMINI_API_KEY=your_api_key
```

**4. Start the server**

```
uvicorn main:app --reload
```

**5. Play!**

Open **http://localhost:8000** in your browser.

> Don't open `index.html` by double-clicking it. Browsers block loading the 3D model and sounds from local files, so the game must be served through the server.

---

## ⚙️ Configuration

In `backend/.env`:

| Variable | Description | Default |
|---|---|---|
| `GEMINI_API_KEY` | Gemini API key (required) | — |
| `GEMINI_MODEL` | Gemini model to use | `gemini-3.8-flash` |

---

## 📁 Project Structure

```
MindDrift/
├── backend/
│   ├── main.py            # FastAPI server: API + serves the game files
│   ├── ai_manager.py      # Guessing, 3D code and new questions with Gemini
│   ├── db_manager.py      # SQLite cache of confirmed guesses
│   ├── questions_data.py  # The 15 fixed starting questions
│   ├── requirements.txt
│   └── .env.example       # API key template
└── frontend/
    ├── index.html
    ├── style.css
    ├── js/
    │   ├── main.js          # Game flow, question zones, result screens
    │   ├── scene.js         # Three.js scene: road, signs, car
    │   ├── car_controls.js  # Lane switching and driving
    │   ├── audio_manager.js # Music and sound effects
    │   └── api_client.js    # Communication with the backend
    └── assets/            # Car model and sounds
```

**API endpoints**

| Method | Path | Description |
|---|---|---|
| `GET` | `/start-game` | Returns the first 15 questions |
| `POST` | `/predict` | Returns a guess and a 3D scene based on the answers |
| `POST` | `/continue-game` | Generates 5 new questions after a wrong guess |
| `POST` | `/confirm-success` | Saves a correct guess to the cache |

---

## 🔧 Tech Stack

- **Frontend:** JavaScript (ES Modules), [Three.js](https://threejs.org/)
- **Backend:** Python, [FastAPI](https://fastapi.tiangolo.com/), Uvicorn
- **AI:** Google Gemini ([google-genai](https://github.com/googleapis/python-genai) SDK)
- **Database:** SQLite
