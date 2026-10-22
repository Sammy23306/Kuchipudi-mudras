"""Hand-pose detection and mudra similarity scoring using MediaPipe Hand Landmarker.

Similarity is computed from features that do not depend on camera angle, hand size,
or which hand (left/right) is used:
  * flexion angle at each finger joint (15 angles)
  * spread angle between neighbouring fingers (4 angles)
  * fingertip-to-fingertip / fingertip-to-palm distances, normalised by palm size
"""
from __future__ import annotations

import threading
from dataclasses import dataclass

import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
from PIL import Image, ImageDraw, ImageOps

from .data import APP_DIR

MODEL_PATH = APP_DIR / "models" / "hand_landmarker.task"

# Similarity (0-100) needed to pass an assessment.
PASS_THRESHOLD = 65

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17),
]
FINGER_CHAINS = [
    [0, 1, 2, 3, 4],      # thumb
    [0, 5, 6, 7, 8],      # index
    [0, 9, 10, 11, 12],   # middle
    [0, 13, 14, 15, 16],  # ring
    [0, 17, 18, 19, 20],  # little
]
TIP_PAIRS = [
    (4, 8), (4, 12), (4, 16), (4, 20),   # thumb to each fingertip
    (8, 12), (12, 16), (16, 20),         # neighbouring fingertips
    (4, 5), (4, 13),                     # thumb to index / ring base
    (8, 0), (12, 0), (16, 0), (20, 0),   # fingertip to wrist (curl)
]


@dataclass
class HandPose:
    image_landmarks: np.ndarray  # (21, 3) normalised to image size
    world_landmarks: np.ndarray  # (21, 3) metric, hand-centred
    features: np.ndarray


_lock = threading.Lock()
_landmarker = None


def _get_landmarker():
    global _landmarker
    if _landmarker is None:
        options = vision.HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=str(MODEL_PATH)),
            running_mode=vision.RunningMode.IMAGE,
            num_hands=2,
            min_hand_detection_confidence=0.3,
            min_hand_presence_confidence=0.3,
        )
        _landmarker = vision.HandLandmarker.create_from_options(options)
    return _landmarker


def _angle(a: np.ndarray, b: np.ndarray) -> float:
    cos = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9)
    return float(np.arccos(np.clip(cos, -1.0, 1.0)))


def compute_features(world: np.ndarray) -> np.ndarray:
    angles = []
    for chain in FINGER_CHAINS:
        for i in range(1, 4):
            v1 = world[chain[i]] - world[chain[i - 1]]
            v2 = world[chain[i + 1]] - world[chain[i]]
            angles.append(_angle(v1, v2))
    dirs = [world[c[4]] - world[c[1]] for c in FINGER_CHAINS]
    spreads = [_angle(dirs[i], dirs[i + 1]) for i in range(4)]
    palm = np.linalg.norm(world[9] - world[0]) + 1e-9
    dists = [np.linalg.norm(world[a] - world[b]) / palm for a, b in TIP_PAIRS]
    return np.concatenate([angles, spreads, dists]).astype(np.float32)


# Typical spread of each feature group, used to put them on a common scale.
_SCALE = np.array([0.6] * 15 + [0.5] * 4 + [0.45] * len(TIP_PAIRS), dtype=np.float32)


def _detect_once(img: Image.Image) -> HandPose | None:
    arr = np.ascontiguousarray(np.asarray(img.convert("RGB")), dtype=np.uint8)
    with _lock:
        result = _get_landmarker().detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=arr))
    if not result.hand_landmarks:
        return None

    # Several hands in frame: use the biggest one.
    def area(lms):
        xs, ys = [p.x for p in lms], [p.y for p in lms]
        return (max(xs) - min(xs)) * (max(ys) - min(ys))

    best = max(range(len(result.hand_landmarks)), key=lambda i: area(result.hand_landmarks[i]))
    image_lm = np.array([[p.x, p.y, p.z] for p in result.hand_landmarks[best]], dtype=np.float32)
    world_lm = np.array([[p.x, p.y, p.z] for p in result.hand_world_landmarks[best]], dtype=np.float32)
    return HandPose(image_lm, world_lm, compute_features(world_lm))


def detect_hand(img: Image.Image, thorough: bool = False) -> HandPose | None:
    """Find the main hand in an image. `thorough` also tries padded / mirrored copies."""
    img = ImageOps.exif_transpose(img).convert("RGB")
    img.thumbnail((960, 960))
    pose = _detect_once(img)
    if pose is not None or not thorough:
        return pose
    w, h = img.size
    for pad in (0.25, 0.5):
        padded = ImageOps.expand(img, border=int(max(w, h) * pad), fill=(0, 0, 0))
        for candidate in (padded, ImageOps.mirror(padded)):
            pose = _detect_once(candidate)
            if pose is not None:
                return pose
    return None


def similarity(a: HandPose, b: HandPose) -> float:
    """Similarity between two hand poses, 0 (different) to 100 (identical)."""
    diff = (a.features - b.features) / _SCALE
    d = float(np.sqrt(np.mean(diff ** 2)))
    return round(100.0 * float(np.exp(-(d ** 2) / 0.5)), 1)


def reference_variants(img: Image.Image) -> list[HandPose]:
    """Poses for a reference picture, plus mirrored / slightly rotated copies.

    The landmark model's 3D estimate shifts a little with handedness and tilt, so
    comparing against several views of the reference makes scoring far more stable.
    """
    img = ImageOps.exif_transpose(img).convert("RGB")
    poses = []
    for base in (img, ImageOps.mirror(img)):
        for rot in (0, 15, -15):
            view = base.rotate(rot, expand=True) if rot else base
            pose = detect_hand(view, thorough=(rot == 0))
            if pose is not None:
                poses.append(pose)
    return poses


def best_similarity(refs: list[HandPose], pose: HandPose) -> float:
    return max((similarity(r, pose) for r in refs), default=0.0)


def assess(capture: HandPose, target: str, references: dict[str, list[HandPose]]) -> dict:
    """Score a captured hand against the target mudra (and all others for context)."""
    scores = {name: best_similarity(refs, capture) for name, refs in references.items() if refs}
    ranking = sorted(scores, key=lambda n: -scores[n])
    score = scores.get(target, 0.0)
    rank = ranking.index(target) + 1 if target in ranking else len(ranking)
    passed = score >= PASS_THRESHOLD or (rank == 1 and score >= PASS_THRESHOLD - 20)
    return {
        "score": score,
        "rank": rank,
        "passed": bool(passed),
        "closest": ranking[0] if ranking else None,
        "closest_score": scores[ranking[0]] if ranking else 0.0,
    }


def draw_landmarks(img: Image.Image, pose: HandPose) -> Image.Image:
    img = ImageOps.exif_transpose(img).convert("RGB")
    img.thumbnail((960, 960))
    out = img.copy()
    draw = ImageDraw.Draw(out)
    w, h = out.size
    pts = [(p[0] * w, p[1] * h) for p in pose.image_landmarks]
    lw = max(2, w // 180)
    for a, b in HAND_CONNECTIONS:
        draw.line([pts[a], pts[b]], fill=(242, 163, 58), width=lw)
    r = max(3, w // 140)
    for x, y in pts:
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(158, 27, 50), outline=(255, 247, 236))
    return out
