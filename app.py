"""Nritya Hasta — learn, identify and practise Kuchipudi Asamyuta Hasta mudras.

Run locally:  streamlit run app.py
"""
from __future__ import annotations

import base64
import io
import random
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from PIL import Image

from mudra.data import APP_DIR, Mudra, batches, load_mudras
from mudra.styles import esc, inject_css, page_header, progress_bar

st.set_page_config(page_title="Nritya Hasta · Kuchipudi Mudras", page_icon="🪷", layout="wide")
inject_css()

ASSESS_COUNT = 10
QUIZ_SIZE = 5
COUNTDOWN_SECONDS = 5

_mudra_cam = components.declare_component("mudra_cam", path=str(APP_DIR / "components" / "mudra_cam"))


# ---------------------------------------------------------------- data & state
@st.cache_data
def get_mudras() -> list[Mudra]:
    return load_mudras()


@st.cache_resource(show_spinner=False)
def get_references() -> dict:
    """Hand landmarks for every reference picture (computed once per server)."""
    from mudra.pose import reference_variants

    return {m.name: reference_variants(Image.open(m.image_path)) for m in get_mudras()}


@st.cache_data
def thumb_uri(path: str, size: int = 160) -> str:
    img = Image.open(path).convert("RGB")
    img.thumbnail((size, size))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


MUDRAS = get_mudras()
BY_ID = {m.id: m for m in MUDRAS}
BATCHES = batches(MUDRAS)

ss = st.session_state
ss.setdefault("page", "home")
ss.setdefault("learned", set())
ss.setdefault("identified", set())
ss.setdefault("passed", set())
ss.setdefault("learn_pos", 0)
ss.setdefault("quiz", None)
ss.setdefault("assess", None)


def go(page: str) -> None:
    ss.page = page
    st.rerun()


def back_home() -> None:
    if st.button("← Home", key=f"home_{ss.page}"):
        go("home")


# ---------------------------------------------------------------- home
TILES = [
    ("learn", "🪷", "Learn Mudras", "Study each hand gesture: its name, form and meaning, in batches of five.",
     "#f2a33a", "rgba(242,163,58,.16)", "learned", "explored"),
    ("identify", "🎴", "Identify Mudras", "Flashcards with four choices. Can you name the mudra from its picture?",
     "#9e1b32", "rgba(158,27,50,.12)", "identified", "named correctly"),
    ("assess", "📸", "Assess My Mudras", "Show your hand to the camera and get instant pass / fail feedback.",
     "#5b0e2d", "rgba(91,14,45,.12)", "passed", "performed"),
]


def page_home() -> None:
    total = len(MUDRAS)
    st.markdown(
        f"""
        <div class="hero">
          <div class="eyebrow">Kuchipudi · Asamyuta Hasta</div>
          <h1>Nritya Hasta</h1>
          <p>The language of the hands. Learn the {total} single-hand mudras of Kuchipudi,
             test your recognition, then perform them in front of your camera.</p>
          <div class="stats">
            <div class="stat"><b>{len(ss.learned)}/{total}</b><span>mudras learned</span></div>
            <div class="stat"><b>{len(ss.identified)}/{total}</b><span>identified</span></div>
            <div class="stat"><b>{len(ss.passed)}/{total}</b><span>performed</span></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    cols = st.columns(3, gap="large")
    for col, (key, icon, title, desc, accent, soft, progress_key, verb) in zip(cols, TILES):
        done = len(ss[progress_key])
        with col:
            st.markdown(
                f"""
                <div class="tile" style="--accent:{accent};--accent-soft:{soft}">
                  <div class="icon">{icon}</div>
                  <h3>{title}</h3>
                  <p>{desc}</p>
                  {progress_bar(done / total, f"{done} of {total} {verb}", accent)}
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(f"Open {title}", key=f"tile_{key}", type="primary", width="stretch"):
                go(key)


# ---------------------------------------------------------------- learn
def page_learn() -> None:
    back_home()
    page_header("🪷", "Learn Mudras", f"{len(MUDRAS)} mudras in {len(BATCHES)} batches of five")

    batch_idx = st.segmented_control(
        "Batch", options=list(range(len(BATCHES))), format_func=lambda i: f"Batch {i + 1}",
        key="learn_batch", default=0, label_visibility="collapsed",
    )
    if batch_idx is None:
        batch_idx = 0
    if ss.get("_learn_batch_seen") != batch_idx:
        ss._learn_batch_seen = batch_idx
        ss.learn_pos = 0
    batch = BATCHES[batch_idx]
    pos = min(ss.learn_pos, len(batch) - 1)
    mudra = batch[pos]
    ss.learned.add(mudra.id)

    dots = "".join(
        f'<span class="{"on" if i == pos else ("seen" if m.id in ss.learned else "")}"></span>'
        for i, m in enumerate(batch)
    )
    prev_col, dots_col, next_col = st.columns([1, 2, 1])
    with prev_col:
        if st.button("← Previous", disabled=pos == 0, width="stretch"):
            ss.learn_pos = pos - 1
            st.rerun()
    with dots_col:
        st.markdown(f'<div class="dots">{dots}</div>', unsafe_allow_html=True)
    with next_col:
        if pos < len(batch) - 1:
            if st.button("Next →", type="primary", width="stretch"):
                ss.learn_pos = pos + 1
                st.rerun()
        elif st.button("Quiz me on this batch 🎴", type="primary", width="stretch"):
            start_quiz([m.id for m in batch])
            go("identify")

    img_col, txt_col = st.columns([1, 1.1], gap="large")
    with img_col:
        st.image(str(mudra.image_path), width="stretch")
    with txt_col:
        usage = f"<h4>Used to depict</h4><p>{esc(mudra.usage)}</p>" if mudra.usage else ""
        st.markdown(
            f"""
            <div class="mudra-card">
              <div class="num">Batch {batch_idx + 1} · Mudra {pos + 1} of {len(batch)}</div>
              <h2>{esc(mudra.name)}</h2>
              <h4>How to form it</h4><p>{esc(mudra.how_to)}</p>
              {usage}
            </div>
            """,
            unsafe_allow_html=True,
        )

    if pos == len(batch) - 1 and all(m.id in ss.learned for m in batch):
        st.success(f"You've studied all of Batch {batch_idx + 1}. Test yourself with the quiz, or pick another batch above.")


# ---------------------------------------------------------------- identify
def start_quiz(ids: list[int]) -> None:
    ids = list(ids)
    random.shuffle(ids)
    questions = []
    for mid in ids[:QUIZ_SIZE]:
        others = random.sample([m.id for m in MUDRAS if m.id != mid], 3)
        options = others + [mid]
        random.shuffle(options)
        questions.append({"id": mid, "options": options, "answer": None})
    ss.quiz = {"questions": questions, "i": 0}


def page_identify() -> None:
    back_home()
    page_header("🎴", "Identify Mudras", "Pick the right name for each picture")
    quiz = ss.quiz

    if quiz is None:
        st.markdown("#### Choose a set of five mudras")
        choice = st.segmented_control(
            "Set", options=["mixed"] + list(range(len(BATCHES))),
            format_func=lambda i: "🎲 Surprise mix" if i == "mixed" else f"Batch {i + 1}",
            default="mixed", label_visibility="collapsed",
        )
        if st.button("Start flashcards", type="primary"):
            if choice in (None, "mixed"):
                ids = random.sample([m.id for m in MUDRAS], QUIZ_SIZE)
            else:
                ids = [m.id for m in BATCHES[choice]]
            start_quiz(ids)
            st.rerun()
        return

    questions = quiz["questions"]
    if quiz["i"] >= len(questions):
        quiz_summary(questions)
        return

    q = questions[quiz["i"]]
    target = BY_ID[q["id"]]
    pills = "".join(
        f'<span class="{"now" if i == quiz["i"] else ("pass" if qq["answer"] == qq["id"] else "fail" if qq["answer"] is not None else "")}">{i + 1}</span>'
        for i, qq in enumerate(questions)
    )
    st.markdown(f'<div class="pill-row">{pills}</div>', unsafe_allow_html=True)

    img_col, opt_col = st.columns([1, 1], gap="large")
    with img_col:
        st.image(str(target.image_path), width="stretch")
    with opt_col:
        st.markdown(
            f'<div class="flash-meta"><span>Flashcard {quiz["i"] + 1} of {len(questions)}</span>'
            f'<span>Score: {sum(qq["answer"] == qq["id"] for qq in questions)}</span></div>'
            '<div class="flash-q">Which mudra is this?</div>',
            unsafe_allow_html=True,
        )
        if q["answer"] is None:
            for row in (q["options"][:2], q["options"][2:]):
                c1, c2 = st.columns(2)
                for c, oid in zip((c1, c2), row):
                    if c.button(BY_ID[oid].name, key=f"opt_{quiz['i']}_{oid}", width="stretch"):
                        q["answer"] = oid
                        if oid == q["id"]:
                            ss.identified.add(oid)
                        st.rerun()
        else:
            for oid in q["options"]:
                cls = "correct" if oid == q["id"] else ("wrong" if oid == q["answer"] else "")
                mark = " ✓" if oid == q["id"] else (" ✗" if oid == q["answer"] else "")
                st.markdown(f'<div class="answer {cls}">{esc(BY_ID[oid].name)}{mark}</div>', unsafe_allow_html=True)
            if q["answer"] == q["id"]:
                st.markdown(f'<div class="feedback good">Correct! This is {esc(target.name)}.</div>', unsafe_allow_html=True)
            else:
                st.markdown(
                    f'<div class="feedback bad">Not quite. This is <b>{esc(target.name)}</b>: {esc(target.how_to)}</div>',
                    unsafe_allow_html=True,
                )
            last = quiz["i"] == len(questions) - 1
            if st.button("See my score →" if last else "Next card →", type="primary"):
                quiz["i"] += 1
                st.rerun()


def quiz_summary(questions: list[dict]) -> None:
    correct = sum(q["answer"] == q["id"] for q in questions)
    total = len(questions)
    stars = "★" * correct + "☆" * (total - correct)
    msg = ["Keep learning, you'll get there!", "A good start!", "Getting there!", "Nice work!", "Excellent!", "Perfect! Every mudra right!"][
        min(5, round(correct / total * 5))
    ]
    st.markdown(
        f'<div class="scorecard"><div class="big"><em>{correct}</em> out of {total} correct</div>'
        f'<div class="stars">{stars}</div><div class="sub">{msg}</div></div>',
        unsafe_allow_html=True,
    )
    for q in questions:
        m = BY_ID[q["id"]]
        ok = q["answer"] == q["id"]
        detail = "" if ok else f' <span class="small-muted">(you chose {esc(BY_ID[q["answer"]].name)})</span>'
        st.markdown(
            f'<div class="result-row"><img src="{thumb_uri(str(m.image_path))}">'
            f'<div class="name">{esc(m.name)}{detail}</div>'
            f'<div class="tag {"pass" if ok else "fail"}">{"Correct" if ok else "Missed"}</div></div>',
            unsafe_allow_html=True,
        )
    c1, c2, _ = st.columns([1, 1, 2])
    if c1.button("↺ Same cards again", width="stretch"):
        start_quiz([q["id"] for q in questions])
        st.rerun()
    if c2.button("New set", type="primary", width="stretch"):
        ss.quiz = None
        st.rerun()


# ---------------------------------------------------------------- assess
def analyse_capture(data_url: str, target: Mudra) -> dict:
    from mudra.pose import assess, detect_hand, draw_landmarks

    raw = base64.b64decode(data_url.split(",", 1)[1])
    img = Image.open(io.BytesIO(raw)).convert("RGB")
    pose = detect_hand(img, thorough=True)
    if pose is None:
        return {"status": "nohand", "passed": False, "score": 0.0, "closest": None, "image": raw}
    result = assess(pose, target.name, get_references())
    annotated = draw_landmarks(img, pose)
    buf = io.BytesIO()
    annotated.save(buf, format="JPEG", quality=85)
    return {"status": "ok", **result, "image": buf.getvalue()}


def page_assess() -> None:
    back_home()
    page_header("📸", "Assess My Mudras", f"Perform {ASSESS_COUNT} mudras in front of your camera")
    a = ss.assess

    if a is None:
        st.markdown(
            f"""
            <div class="tips"><b>How it works</b>
            <ol>
              <li>You'll get {ASSESS_COUNT} random mudras, one at a time, with name and picture.</li>
              <li>The name and description are read aloud (you can skip the narration).</li>
              <li>A {COUNTDOWN_SECONDS}-second countdown starts, then your camera takes a photo.</li>
              <li>Your hand posture is compared with the reference and announced as <b>pass</b> or <b>fail</b>.</li>
            </ol>
            <b>Tips:</b> good light, plain background, one hand clearly in view, about an arm's length from the camera.
            Turn your sound on.
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Start assessment", type="primary"):
            with st.spinner("Preparing the reference mudras (first time only)…"):
                try:
                    refs = get_references()
                except Exception as exc:  # e.g. missing system library on the server
                    st.error(
                        "The hand-tracking engine could not start, so the assessment is unavailable. "
                        f"Details: {type(exc).__name__}: {exc}"
                    )
                    return
            pool = [m.id for m in MUDRAS if refs.get(m.name)]
            ss.assess = {"ids": random.sample(pool, min(ASSESS_COUNT, len(pool))), "i": 0, "results": {}, "nonce": None}
            st.rerun()
        return

    ids, i, results = a["ids"], a["i"], a["results"]
    if i >= len(ids):
        assess_summary(a)
        return

    target = BY_ID[ids[i]]
    pills = "".join(
        f'<span class="{"now" if k == i else ("pass" if results.get(k, {}).get("passed") else "fail" if k in results else "")}">{k + 1}</span>'
        for k in range(len(ids))
    )
    passed_so_far = sum(1 for r in results.values() if r["passed"])
    failed_so_far = len([k for k in results if k < i and not results[k]["passed"]])
    st.markdown(
        f'<div class="pill-row">{pills}</div>'
        f'<div class="small-muted">Mudra {i + 1} of {len(ids)} · ✅ {passed_so_far} passed · ❌ {failed_so_far} failed</div>',
        unsafe_allow_html=True,
    )

    ref_col, cam_col = st.columns([1, 1.25], gap="large")
    with ref_col:
        st.markdown(f'<div class="ref-name">{esc(target.name)}</div>', unsafe_allow_html=True)
        st.image(str(target.image_path), width="stretch")
        st.markdown(f'<div class="small-muted">{esc(target.how_to)}</div>', unsafe_allow_html=True)

    current = results.get(i)
    with cam_col:
        value = _mudra_cam(
            key="mudra_cam",
            default=None,
            idx=i,
            name=target.name,
            speech=f"{target.name}. {target.description}",
            countdown=COUNTDOWN_SECONDS,
            is_last=i == len(ids) - 1,
            result=None if current is None else {k: v for k, v in current.items() if k != "image"},
        )
        if current is not None and current.get("status") == "ok":
            st.image(current["image"], caption="Your hand, as the app saw it", width="stretch")

    if value and value.get("nonce") != a["nonce"] and value.get("idx") == i:
        a["nonce"] = value["nonce"]
        if value["type"] == "capture":
            with st.spinner("Checking your hand posture…"):
                res = analyse_capture(value["image"], target)
            results[i] = res
            if res["passed"]:
                ss.passed.add(target.id)
            st.rerun()
        elif value["type"] == "next":
            if i not in results:
                results[i] = {"status": "skipped", "passed": False, "score": 0.0, "closest": None}
            a["i"] = i + 1
            st.rerun()


def assess_summary(a: dict) -> None:
    results = a["results"]
    total = len(a["ids"])
    passed = sum(1 for r in results.values() if r["passed"])
    st.markdown(
        f'<div class="scorecard"><div class="big"><em>{passed}</em> out of {total} passed</div>'
        f'<div class="stars">{"🪷" * passed}</div>'
        f'<div class="sub">✅ {passed} pass &nbsp;·&nbsp; ❌ {total - passed} fail</div></div>',
        unsafe_allow_html=True,
    )
    for k, mid in enumerate(a["ids"]):
        m = BY_ID[mid]
        r = results.get(k, {"passed": False, "score": 0.0, "status": "skipped"})
        if r["status"] == "ok":
            detail = f'Similarity {round(r["score"])}%'
            if not r["passed"] and r.get("closest") and r["closest"] != m.name:
                detail += f" · looked like {esc(r['closest'])}"
        else:
            detail = "No hand detected"
        st.markdown(
            f'<div class="result-row"><img src="{thumb_uri(str(m.image_path))}">'
            f'<div class="name">{k + 1}. {esc(m.name)} <span class="small-muted">· {detail}</span></div>'
            f'<div class="tag {"pass" if r["passed"] else "fail"}">{"Pass" if r["passed"] else "Fail"}</div></div>',
            unsafe_allow_html=True,
        )
    failed = [mid for k, mid in enumerate(a["ids"]) if not results.get(k, {}).get("passed")]
    c1, c2, _ = st.columns([1, 1.2, 2])
    if c1.button("New assessment", type="primary", width="stretch"):
        ss.assess = None
        st.rerun()
    if failed and c2.button(f"Retry the {len(failed)} I missed", width="stretch"):
        ss.assess = {"ids": failed, "i": 0, "results": {}, "nonce": None}
        st.rerun()


# ---------------------------------------------------------------- router
{"home": page_home, "learn": page_learn, "identify": page_identify, "assess": page_assess}[ss.page]()
