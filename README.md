# Nritya Hasta: Kuchipudi Mudra Studio

A Streamlit app for learning the Asamyuta Hasta (single-hand) mudras of Kuchipudi.

| Page | What it does |
|---|---|
| **Learn Mudras** | Batches of 5, shown as a carousel with name, picture, how to form the mudra, and what it depicts |
| **Identify Mudras** | 5 flashcards, each with 4 name choices, ending with "X out of 5 correct" |
| **Assess My Mudras** | 10 random mudras. Each one is read aloud, then a 5-second countdown runs, the camera takes a photo, the hand posture is compared with the reference, and the result is announced as pass or fail. A final score is shown at the end |

Each home tile has a progress bar. Progress is kept for the current browser session.

## Run locally

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv -r requirements.txt
.venv/Scripts/streamlit run app.py      # Windows
# .venv/bin/streamlit run app.py        # macOS / Linux
```

To test the camera on a phone, open the app over **HTTPS**. Browsers only allow the camera on HTTPS or `localhost`.

## Deploy to Streamlit Community Cloud

1. Push this folder to a GitHub repo. Include the images, the CSV, `models/hand_landmarker.task` and `components/`. `.venv` is git-ignored.
2. On share.streamlit.io, create an app with main file `app.py`. Under **Advanced settings**, pick **Python 3.12**.
3. `packages.txt` installs the system libraries MediaPipe needs.

## How the pose check works

`mudra/pose.py` uses MediaPipe Hand Landmarker to find 21 hand points. It then compares features that don't depend on camera angle, hand size, or which hand you use: the bend of each finger joint, the spread between fingers, and the distances between fingertips. Each reference photo is also analysed in mirrored and slightly rotated copies, which makes scoring stable.

A mudra **passes** when its similarity is at least `PASS_THRESHOLD` (65), or when it is the best match among all mudras and scores at least 45. Change `PASS_THRESHOLD` in `mudra/pose.py` to make the check stricter or more lenient.

## Files

- `app.py`: pages and navigation
- `mudra/data.py`: loads `Asamyuta_Hasta_Mudras_Final.csv` and matches images by the `Image File Name` column, falling back to the mudra-name prefix
- `mudra/pose.py`: hand landmarks and similarity scoring
- `mudra/styles.py`: theme (CSS)
- `components/mudra_cam/index.html`: camera, speech, countdown and capture (a Streamlit component with no build step)
