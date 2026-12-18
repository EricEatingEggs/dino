## Running the Experiment

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd <your-repo-folder>
```

### 2. Set up the environment
```bash
python3 -m venv .venv
source .venv/bin/activate      # macOS / Linux
.venv\Scripts\activate         # Windows
```

### 3. Install dependencies
```bash
pip install pygame numpy
```

### 4. Play the base game
```bash
git switch main
python main.py
```

### 5. Run the experiment from scratch
```bash
git switch ai-mode
python main.py
```

> **Note:** `best_dino.pkl` stores the best run from scratch, reaching a score of **163** after 44 generations.