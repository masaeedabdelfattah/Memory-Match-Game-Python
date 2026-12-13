# 🧠 Memory Match Game

An interactive **AI-powered Memory Matching Game** developed using Python. The game challenges players to find matching pairs of cards while competing against an intelligent computer opponent.

## 🎮 Project Overview

Memory Match is a desktop game where players flip cards to reveal hidden animal images and try to remember their positions to find matching pairs.

The game offers two playing modes:
- **Single Player:** Play and test your memory skills.
- **Play Against Computer:** Challenge an AI opponent that uses a memory-based strategy to find matching pairs.

## ✨ Features

- 🎯 Two game modes: Single Player and vs Computer.
- 🎚️ Two difficulty levels: Easy and Hard.
- 🧠 AI opponent with a memory-based strategy.
- 🃏 Randomized card positions.
- 🐼 Animal images for an interactive experience.
- 🔊 Sound effects and background music.
- 🎨 Animated card flipping.
- 🔄 Restart and Exit options.
- 🖥️ Full-screen support.
- 📊 Score and game progress tracking.

## 🤖 AI Implementation

The computer opponent uses a **Memory-Based AI Strategy** to make intelligent decisions.

Its main logic includes:

1. **Memory Storage:** Stores information about previously revealed cards.
2. **Pair Detection:** Checks whether a matching card is already known.
3. **Intelligent Selection:** Chooses a known matching card when available.
4. **Exploration:** If no known pair exists, it selects an unknown card.
5. **Recall Probability:** Simulates imperfect memory, making the computer's decisions more realistic.

This approach allows the computer to improve its chances of finding matching pairs throughout the game.

## 🛠️ Technologies Used

- **Python** – Core programming language.
- **Tkinter** – Graphical User Interface.
- **Pygame** – Sound effects and background music.
- **Pillow (PIL)** – Image processing and handling.

## 📂 Project Structure

```text
Memory-Match-Game-Python/
│
├── memory.py
├── animals/
│   └── Animal Images
│
├── sounds/
│   └── Sound Effects and Music
│
├── GAME_VEDIO/
│   └── Game Demo
│
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/masaeedabdelfattah/Memory-Match-Game-Python.git
```

### 2. Navigate to the Project Directory

```bash
cd Memory-Match-Game-Python
```

### 3. Install Dependencies

```bash
pip install pygame Pillow
```

### 4. Run the Game

```bash
python memory.py
```

## 🎯 Game Objective

Find all matching pairs of animal cards using your memory and strategy. Challenge yourself or compete against the AI opponent!

## 👩‍💻 Developer

**Mariam Saeed Abdelfattah**

Computer Science Student | Python & AI Enthusiast

- GitHub: [@masaeedabdelfattah](https://github.com/masaeedabdelfattah)

---

⭐ If you like this project, feel free to give it a star!
