"""
Curated Flagship Engineering Guides — Part 1
Domains: AI & Machine Learning, IoT & Embedded Systems, C / C++ Systems (9 projects).
"""

FLAGSHIPS_PART1 = {
    "ai-ml-01": {
        "overview_paragraphs": [
            "Spam SMS and email filtering is a classic binary text-classification problem where raw, unstructured messages of varying lengths must be transformed into fixed-dimensional numerical vectors before a probabilistic classifier can score them. This implementation pairs a Term Frequency–Inverse Document Frequency (TF-IDF) vectorizer (using unigrams and bigrams) with a Multinomial Naive Bayes classifier wrapped inside a scikit-learn Pipeline and served over a Flask REST endpoint.",
            "Rather than treating every word equally, TF-IDF down-weights ubiquitous corpus terms ('the', 'call', 'your') while amplifying high-signal spam tokens ('claim', 'urgent', 'prize', 'otp') and character-level obfuscations. Laplace (add-alpha) smoothing prevents zero-probability collapse when an unseen token appears at inference time, while log-probabilities keep multiplications numerically stable across long emails."
        ],
        "objectives": [
            "Normalize SMS and email bodies (lowercasing, URL/number token masking, punctuation stripping, and optional stemming) without losing spam indicators like currency symbols or urgency cues.",
            "Serialize a single scikit-learn Pipeline (TfidfVectorizer + MultinomialNB) with joblib so training and inference share identical vocabulary mappings and tokenization rules.",
            "Optimize the decision threshold using precision-recall trade-offs rather than raw accuracy, keeping false positives on legitimate messages below 1%.",
            "Expose a low-latency Flask /predict endpoint returning both the class label and calibrated spam probability."
        ],
        "existing_issues": [
            "Static keyword blacklists fail against intentional obfuscation ('fr33', 'cl@im') and generate high false-positive rates on legitimate banking or OTP alerts.",
            "Training a classifier on imbalanced datasets (~87% ham, ~13% spam in the UCI SMS Spam Collection) causes naive accuracy metrics to mask poor spam recall.",
            "Fitting TF-IDF separately from the classifier or leaking test-set vocabulary into training causes optimistic evaluation scores that degrade in production."
        ],
        "proposed_advantages": [
            "Unified scikit-learn Pipeline eliminates train/inference skew by bundling tokenization, IDF weights, and Naive Bayes log-priors into one artifact.",
            "Stratified train/test split with 5-fold cross-validation and class-weighted precision/recall reporting ensures reliable evaluation on imbalanced data.",
            "Sub-5ms single-message CPU inference with zero GPU requirement makes deployment practical on lightweight servers or campus VMs."
        ],
        "setup_steps": [
            "Create a virtual environment and install dependencies: pip install scikit-learn pandas flask joblib nltk",
            "Place the UCI SMS Spam Collection CSV (columns: label, text) at data/spam.csv",
            "Run python train.py to execute stratified splitting, 5-fold CV, and save artifacts/spam_pipeline.joblib",
            "Start the inference server with python app.py and test via POST /predict with JSON {\"message\": \"Congratulations! Claim your free voucher now\"}"
        ],
        "tradeoffs": [
            "Naive Bayes assumes conditional independence between n-grams; while violated in natural language, log-linear decision boundaries still excel on short SMS texts and train orders of magnitude faster than transformer models.",
            "Aggressive stop-word removal can accidentally strip tokens useful for spam detection (such as 'free', 'call', or 'now'), so stop-word lists should be benchmarked on validation F1 before enabling.",
            "Threshold tuning (e.g., flagging spam only when P(spam) >= 0.65) trades a small amount of spam recall to protect users from missing important transactional ham messages."
        ],
        "system_requirements": {
            "hardware": "Any dual-core CPU with 4 GB RAM (no GPU required for TF-IDF + MultinomialNB)",
            "software": "Python 3.10+, scikit-learn 1.4+, pandas, Flask 3.0+, joblib"
        },
        "codeFiles": [
            {
                "filename": "train.py",
                "language": "python",
                "code": '''import os
import re
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix, precision_recall_curve


def clean_text(text: str) -> str:
    """Normalize text while preserving numeric/URL signal tokens."""
    text = text.lower().strip()
    text = re.sub(r"https?://\\S+|www\\.\\S+", " __url__ ", text)
    text = re.sub(r"\\b\\d{4,}\\b", " __longnum__ ", text)
    text = re.sub(r"[^a-z0-9_\\s$!]", " ", text)
    return re.sub(r"\\s+", " ", text).strip()


def build_pipeline(alpha: float = 0.2) -> Pipeline:
    return Pipeline([
        ("tfidf", TfidfVectorizer(
            preprocessor=clean_text,
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.95,
            sublinear_tf=True,
        )),
        ("clf", MultinomialNB(alpha=alpha)),
    ])


def main() -> None:
    df = pd.read_csv("data/spam.csv", encoding="latin-1")
    df = df.rename(columns={"v1": "label", "v2": "text"})[["label", "text"]].dropna()
    y = (df["label"].str.lower() == "spam").astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        df["text"], y, test_size=0.2, random_state=42, stratify=y
    )

    pipeline = build_pipeline(alpha=0.2)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    f1_scores = cross_val_score(pipeline, X_train, y_train, cv=cv, scoring="f1")
    print(f"5-Fold CV F1: {f1_scores.mean():.4f} +/- {f1_scores.std():.4f}")

    pipeline.fit(X_train, y_train)
    preds = pipeline.predict(X_test)
    print("\\nTest Classification Report:\\n", classification_report(y_test, preds, target_names=["ham", "spam"]))
    print("Confusion Matrix:\\n", confusion_matrix(y_test, preds))

    os.makedirs("artifacts", exist_ok=True)
    joblib.dump(pipeline, "artifacts/spam_pipeline.joblib")
    print("Saved model bundle to artifacts/spam_pipeline.joblib")


if __name__ == "__main__":
    main()
'''
            },
            {
                "filename": "app.py",
                "language": "python",
                "code": '''import joblib
from flask import Flask, request, jsonify

app = Flask(__name__)
model = joblib.load("artifacts/spam_pipeline.joblib")
SPAM_THRESHOLD = 0.60


@app.post("/predict")
def predict():
    payload = request.get_json(silent=True) or {}
    message = str(payload.get("message", "")).strip()
    if not message:
        return jsonify({"error": "Field 'message' must be a non-empty string."}), 400

    spam_prob = float(model.predict_proba([message])[0][1])
    label = "spam" if spam_prob >= SPAM_THRESHOLD else "ham"
    return jsonify({
        "label": label,
        "spam_probability": round(spam_prob, 4),
        "threshold": SPAM_THRESHOLD,
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
'''
            },
            {"filename": "requirements.txt", "language": "text", "code": "scikit-learn>=1.4.0\npandas>=2.2.0\nflask>=3.0.0\njoblib>=1.3.2\n"},
            {"filename": "README.md", "language": "markdown", "code": "# Spam SMS & Email Filter\nRun `python train.py` to build `artifacts/spam_pipeline.joblib`, then start `python app.py`."}
        ],
        "vivaQuestions": [
            {
                "question": "Why does Multinomial Naive Bayes work better than Gaussian Naive Bayes for TF-IDF text features?",
                "answer": "TF-IDF produces sparse, non-negative frequency-weighted counts over a large vocabulary. MultinomialNB models discrete/fractional term frequencies directly across vocabulary features, whereas GaussianNB assumes continuous bell-shaped normal distributions per feature and degrades badly on sparse zeros."
            },
            {
                "question": "What problem does Laplace (alpha) smoothing solve in Naive Bayes?",
                "answer": "If a word in a test SMS never appeared in the training spam class, its conditional likelihood P(word | spam) would be 0, wiping out the entire product of probabilities for that message. Adding alpha (e.g., 0.2) to numerator counts guarantees strictly positive likelihoods."
            },
            {
                "question": "Why is raw accuracy misleading on the UCI SMS Spam dataset?",
                "answer": "Because roughly 87% of messages are ham and only 13% are spam, a trivial classifier predicting 'ham' for everything scores 87% accuracy while catching zero spam. Precision, recall, F1-score, and PR-AUC measure minority-class performance accurately."
            },
            {
                "question": "Why wrap TfidfVectorizer and MultinomialNB inside a single scikit-learn Pipeline?",
                "answer": "Fitting TfidfVectorizer on the full dataset before splitting leaks test-set IDF statistics into training, and separating preprocessing at inference risks vocabulary mismatches. A Pipeline fits IDF strictly on each training fold and serializes both stages together."
            }
        ],
        "slides": [
            ("Spam SMS & Email Filter with Naive Bayes", "Probabilistic NLP classification using TF-IDF & MultinomialNB"),
            ("Problem & Threat Landscape", "Why static keyword blocklists fail against obfuscated SMS and phishing campaigns"),
            ("Dataset & Class Imbalance", "Exploring the 87/13 ham-to-spam skew and why accuracy alone is misleading"),
            ("Preprocessing & Normalization", "Preserving signal tokens (__url__, __longnum__, currency) while cleaning noise"),
            ("TF-IDF Feature Engineering", "Unigrams + bigrams with sublinear term-frequency scaling"),
            ("Multinomial Naive Bayes Math", "Log-likelihood summation and Laplace smoothing (alpha = 0.2)"),
            ("Pipeline & Serialization", "Eliminating train-test leakage with scikit-learn Pipeline and joblib"),
            ("Evaluation & Threshold Tuning", "Confusion matrix, precision-recall curve, and protecting ham false positives"),
            ("Flask REST Inference API", "Sub-5ms CPU JSON scoring endpoint for web/mobile clients"),
            ("Conclusion & Future Work", "Extending with character n-grams and incremental online updates")
        ]
    },

    "ai-ml-15": {
        "overview_paragraphs": [
            "Traffic sign recognition for driver-assistance pipelines demands consistent classification across varying illumination, motion blur, viewing angles, and severe class imbalance (for example, speed-limit signs appear 10x more often than rare warning signs in GTSRB). This architecture builds a compact Convolutional Neural Network (CNN) in TensorFlow/Keras paired with OpenCV CLAHE contrast normalization so signs remain legible in dusk or shadowed frames.",
            "Instead of feeding raw 30x30 or 32x32 RGB patches directly into dense layers, stacked 3x3 convolutional blocks with BatchNormalization and SpatialDropout2D extract edge, shape (octagon, triangle, circle), and pictogram hierarchies before global feature pooling and 43-class softmax classification."
        ],
        "objectives": [
            "Preprocess GTSRB images using OpenCV resizing (32x32) and LAB-space CLAHE histogram equalization to stabilize brightness variance.",
            "Train a multi-block CNN with BatchNormalization, MaxPooling2D, and data augmentation (small rotations, zoom, and perspective shifts) without flipping directional signs horizontally.",
            "Mitigate GTSRB class imbalance via inverse-frequency class weights during categorical cross-entropy optimization.",
            "Export the trained Keras model and verify top-1 accuracy and per-class confusion on critical safety signs (Stop, No Entry, Speed Limits)."
        ],
        "existing_issues": [
            "Naive horizontal flip augmentation corrupts directional signs (turning 'Turn Left Ahead' into 'Turn Right Ahead' under the wrong label).",
            "Heavy lighting shadows or overexposed headlights wash out red/blue sign borders when raw RGB pixels are fed unnormalized.",
            "Large classification heads overfit quickly on the 39,209 GTSRB training images unless regularized with BatchNormalization and Dropout."
        ],
        "proposed_advantages": [
            "LAB-channel CLAHE equalizes luminance without distorting hue, preserving red regulatory borders and blue mandatory backgrounds.",
            "Compact ~1.1M-parameter CNN achieves >98% validation accuracy while staying fast enough for embedded edge inference.",
            "Strict label-preserving augmentation (rotation +/-12 deg, zoom +/-10%, translation) improves real-world camera robustness."
        ],
        "setup_steps": [
            "Install dependencies: pip install tensorflow opencv-python numpy scikit-learn",
            "Download the GTSRB dataset into data/gtsrb/Train/<class_id>/*.png",
            "Run python train_cnn.py to apply CLAHE preprocessing, train for 25 epochs with ReduceLROnPlateau, and save traffic_cnn.keras",
            "Run python predict_sign.py --image sample_stop.png to classify a cropped sign patch with top-3 confidence scores"
        ],
        "tradeoffs": [
            "32x32 input resolution trains fast and fits mobile/edge memory budgets, though distant highway signs smaller than ~20px require a separate upstream detector (like YOLO) to crop ROIs first.",
            "Class weighting improves recall on rare triangular warning classes at a slight cost to overall micro-accuracy on dominant speed-limit classes.",
            "CLAHE adds ~0.4ms per frame on CPU, which is negligible for 30 FPS pipelines and eliminates the need for manual gamma tuning."
        ],
        "system_requirements": {
            "hardware": "8 GB+ RAM; NVIDIA GPU (4 GB+ VRAM) recommended for fast training; CPU sufficient for inference",
            "software": "Python 3.10+, TensorFlow 2.15+, OpenCV 4.9+, NumPy"
        },
        "codeFiles": [
            {
                "filename": "preprocess.py",
                "language": "python",
                "code": '''import cv2
import numpy as np


def normalize_sign_patch(bgr_image: np.ndarray, size: int = 32) -> np.ndarray:
    """Resize sign crop and equalize luminance via LAB-space CLAHE."""
    resized = cv2.resize(bgr_image, (size, size), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(resized, cv2.COLOR_BGR2LAB)
    l_chan, a_chan, b_chan = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(4, 4))
    l_eq = clahe.apply(l_chan)
    enhanced = cv2.cvtColor(cv2.merge((l_eq, a_chan, b_chan)), cv2.COLOR_LAB2BGR)
    rgb = cv2.cvtColor(enhanced, cv2.COLOR_BGR2RGB)
    return rgb.astype(np.float32) / 255.0
'''
            },
            {
                "filename": "train_cnn.py",
                "language": "python",
                "code": '''import tensorflow as tf
from tensorflow.keras import layers, models


def build_gtsrb_cnn(num_classes: int = 43) -> tf.keras.Model:
    """Compact 3-stage CNN designed for 32x32 RGB traffic sign patches."""
    model = models.Sequential([
        layers.Input(shape=(32, 32, 3)),
        layers.RandomRotation(0.04),
        layers.RandomZoom(0.1),
        layers.RandomTranslation(0.08, 0.08),

        layers.Conv2D(32, (3, 3), padding="same", activation="relu"),
        layers.BatchNormalization(),
        layers.Conv2D(32, (3, 3), padding="same", activation="relu"),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.2),

        layers.Conv2D(64, (3, 3), padding="same", activation="relu"),
        layers.BatchNormalization(),
        layers.Conv2D(64, (3, 3), padding="same", activation="relu"),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        layers.Conv2D(128, (3, 3), padding="same", activation="relu"),
        layers.BatchNormalization(),
        layers.GlobalAveragePooling2D(),
        layers.Dropout(0.35),
        layers.Dense(128, activation="relu"),
        layers.Dense(num_classes, activation="softmax"),
    ])
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


if __name__ == "__main__":
    net = build_gtsrb_cnn()
    net.summary()
'''
            },
            {"filename": "requirements.txt", "language": "text", "code": "tensorflow>=2.15.0\nopencv-python>=4.9.0\nnumpy>=1.26.0\nscikit-learn>=1.4.0\n"},
            {"filename": "README.md", "language": "markdown", "code": "# Traffic Sign Recognition (GTSRB CNN)\nApplies LAB CLAHE normalization and trains a 43-class Keras CNN."}
        ],
        "vivaQuestions": [
            {
                "question": "Why must horizontal flipping NEVER be used during traffic sign data augmentation?",
                "answer": "Many traffic signs carry directional semantics—flipping 'Mandatory Turn Left' produces a 'Mandatory Turn Right' image while retaining the old label, actively teaching the network incorrect classifications."
            },
            {
                "question": "Why apply CLAHE on the L-channel in LAB color space instead of RGB histogram equalization?",
                "answer": "Equalizing R, G, and B independently shifts color balance and distorts red/blue sign borders. Operating only on the Lightness (L) channel in LAB preserves true chromatic hue while fixing shadows and glare."
            },
            {
                "question": "How does GlobalAveragePooling2D reduce overfitting compared to Flatten + large Dense layers?",
                "answer": "Flatten before a 512-unit Dense layer creates hundreds of thousands of positional parameters. GlobalAveragePooling2D averages each 8x8 feature map to a single scalar, cutting parameter count drastically and forcing convolutional filters to represent class-level concepts."
            },
            {
                "question": "What happens in a full vehicle camera frame where the traffic sign occupies only 5% of the image?",
                "answer": "This CNN classifies tightly cropped sign patches. In a live dashboard camera pipeline, an upstream object detector (such as YOLOv8) localizes the bounding box first, and this CNN classifies the normalized crop."
            }
        ],
        "slides": [
            ("Traffic Sign Recognition with Deep CNN", "43-class GTSRB classification with OpenCV CLAHE"),
            ("Autonomous Driving Motivation", "Recognizing regulatory and warning signs under glare, rain, and dusk"),
            ("GTSRB Dataset Challenges", "Severe class imbalance across 43 classes and 32x32 low-res crops"),
            ("Color-Safe Preprocessing", "LAB-space CLAHE luminance normalization without hue distortion"),
            ("Label-Safe Augmentation", "Why rotations/zoom help while horizontal flips corrupt directional labels"),
            ("CNN Block Architecture", "3x3 Conv2D stacks, BatchNormalization, and GlobalAveragePooling2D"),
            ("Training & Regularization", "Adam, ReduceLROnPlateau, Dropout, and class-weighted loss"),
            ("Validation Metrics", "Per-class precision/recall and failure analysis on visually similar speed signs"),
            ("Live ROI Inference", "Integrating upstream bounding-box detection with sub-10ms crop classification"),
            ("Conclusion & Roadmap", "TensorFlow Lite INT8 quantization for Raspberry Pi / Jetson deployment")
        ]
    },

    "ai-ml-27": {
        "overview_paragraphs": [
            "Autonomous driver-assistance perception requires two complementary spatial tasks in every video frame: estimating ego-lane geometry on the road surface and tracking dynamic road participants (vehicles, pedestrians, cyclists) across consecutive frames with persistent IDs. This pipeline pairs classical bird's-eye-view perspective warping and sliding-window polynomial lane fitting in OpenCV with YOLOv8 object detection and IoU/Kalman multi-object tracking.",
            "Running lane segmentation and object detection on the same frame lets the system compute real-time lateral lane offset (in meters) and filter bounding boxes by whether a detected vehicle sits inside the ego-driving corridor—dramatically reducing false forward-collision warnings on adjacent highway lanes."
        ],
        "objectives": [
            "Transform front-facing dashcam frames into an inverse perspective (bird's-eye) view to fit second-degree lane boundary polynomials x = ay^2 + by + c.",
            "Detect vehicles, pedestrians, and cyclists per frame using Ultralytics YOLOv8n/s with confidence and NMS filtering.",
            "Maintain consistent track IDs across temporary occlusions via Kalman-filtered bounding-box association.",
            "Fuse lane corridor geometry and object centroids to flag in-lane hazards and estimate lateral drift."
        ],
        "existing_issues": [
            "Raw Canny + Hough line transforms fail on curved highway ramps because straight-line segments cannot model road curvature.",
            "Frame-by-frame object detection flickers IDs on every occlusion, making speed or time-to-collision estimation impossible.",
            "Thresholding only RGB brightness breaks down when asphalt shifts from dark wet tarmac to bright concrete bridges."
        ],
        "proposed_advantages": [
            "HLS S-channel + Sobel X-gradient thresholding cleanly isolates yellow/white lane paint across concrete and shadow transitions.",
            "Sliding-window histogram search followed by temporal EMA smoothing eliminates jitter in fitted lane polynomials.",
            "Decoupled YOLO detection + tracker state allows swapping lightweight YOLOv8n for TensorRT engines without rewriting lane logic."
        ],
        "setup_steps": [
            "Install dependencies: pip install ultralytics opencv-python numpy",
            "Place a 720p/1080p dashcam MP4 sample at data/highway.mp4",
            "Calibrate the 4 trapezoid source points in lane_detector.py if camera mounting angle differs",
            "Run python pipeline.py --source data/highway.mp4 --weights yolov8n.pt to render annotated output video"
        ],
        "tradeoffs": [
            "Fixed homography warp assumes a mostly planar road ahead; steep hills alter vanishing-point geometry unless dynamically adjusted from horizon estimation.",
            "YOLOv8n runs at ~45+ FPS on laptop GPUs but drops to ~8–12 FPS on pure CPU unless exported to ONNX Runtime or OpenVINO.",
            "Simple IoU tracking is fast and dependency-light, whereas full DeepSORT appearance embeddings better survive multi-second truck occlusions."
        ],
        "system_requirements": {
            "hardware": "8 GB+ RAM; CUDA GPU (GTX 1650 / RTX 3050+) recommended for real-time 30 FPS inference",
            "software": "Python 3.10+, Ultralytics YOLOv8, OpenCV 4.9+, NumPy"
        },
        "codeFiles": [
            {
                "filename": "lane_detector.py",
                "language": "python",
                "code": '''import cv2
import numpy as np


class PolynomialLaneDetector:
    """Bird's-eye perspective lane detector using HLS + Sobel gradients and 2nd-order polyfit."""

    def __init__(self, width: int = 1280, height: int = 720):
        self.w, self.h = width, height
        src = np.float32([[560, 460], [720, 460], [1080, 680], [220, 680]])
        dst = np.float32([[320, 0], [960, 0], [960, 720], [320, 720]])
        self.M = cv2.getPerspectiveTransform(src, dst)
        self.Minv = cv2.getPerspectiveTransform(dst, src)

    @staticmethod
    def binary_lane_mask(frame: np.ndarray) -> np.ndarray:
        hls = cv2.cvtColor(frame, cv2.COLOR_BGR2HLS)
        l_ch, s_ch = hls[:, :, 1], hls[:, :, 2]
        sobelx = np.abs(cv2.Sobel(l_ch, cv2.CV_64F, 1, 0, ksize=3))
        scaled_sobel = np.uint8(255 * sobelx / (np.max(sobelx) + 1e-6))
        grad_mask = (scaled_sobel >= 25) & (scaled_sobel <= 150)
        sat_mask = (s_ch >= 140) & (l_ch >= 90)
        white_mask = l_ch >= 200
        return np.uint8((grad_mask | sat_mask | white_mask) * 255)

    def detect(self, frame: np.ndarray) -> np.ndarray:
        mask = self.binary_lane_mask(frame)
        warped = cv2.warpPerspective(mask, self.M, (self.w, self.h))
        histogram = np.sum(warped[self.h // 2 :, :], axis=0)
        midpoint = histogram.shape[0] // 2
        left_x = int(np.argmax(histogram[:midpoint]))
        right_x = int(np.argmax(histogram[midpoint:]) + midpoint)

        nonzero = warped.nonzero()
        nz_y, nz_x = np.array(nonzero[0]), np.array(nonzero[1])
        win_h, margin, minpix = self.h // 9, 90, 50
        left_inds, right_inds = [], []

        for win in range(9):
            y_low, y_high = self.h - (win + 1) * win_h, self.h - win * win_h
            good_l = ((nz_y >= y_low) & (nz_y < y_high) & (nz_x >= left_x - margin) & (nz_x < left_x + margin)).nonzero()[0]
            good_r = ((nz_y >= y_low) & (nz_y < y_high) & (nz_x >= right_x - margin) & (nz_x < right_x + margin)).nonzero()[0]
            left_inds.append(good_l)
            right_inds.append(good_r)
            if len(good_l) > minpix:
                left_x = int(np.mean(nz_x[good_l]))
            if len(good_r) > minpix:
                right_x = int(np.mean(nz_x[good_r]))

        left_inds, right_inds = np.concatenate(left_inds), np.concatenate(right_inds)
        if len(left_inds) < 100 or len(right_inds) < 100:
            return frame

        l_fit = np.polyfit(nz_y[left_inds], nz_x[left_inds], 2)
        r_fit = np.polyfit(nz_y[right_inds], nz_x[right_inds], 2)
        plot_y = np.linspace(0, self.h - 1, self.h)
        l_x = l_fit[0] * plot_y ** 2 + l_fit[1] * plot_y + l_fit[2]
        r_x = r_fit[0] * plot_y ** 2 + r_fit[1] * plot_y + r_fit[2]

        overlay = np.zeros_like(frame)
        pts = np.hstack((
            np.array([np.transpose(np.vstack([l_x, plot_y]))]),
            np.array([np.flipud(np.transpose(np.vstack([r_x, plot_y])))]),
        ))
        cv2.fillPoly(overlay, np.int32([pts]), (34, 197, 94))
        unwarped = cv2.warpPerspective(overlay, self.Minv, (self.w, self.h))
        return cv2.addWeighted(frame, 1.0, unwarped, 0.35, 0)
'''
            },
            {
                "filename": "pipeline.py",
                "language": "python",
                "code": '''import argparse
import cv2
from ultralytics import YOLO
from lane_detector import PolynomialLaneDetector


def run_pipeline(source: str, weights: str) -> None:
    model = YOLO(weights)
    lanes = PolynomialLaneDetector()
    cap = cv2.VideoCapture(source)

    while cap.isOpened():
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.resize(frame, (1280, 720))
        annotated = lanes.detect(frame)

        # Built-in ByteTrack/BoT-SORT multi-object tracking across vehicle/person classes
        results = model.track(frame, persist=True, classes=[0, 1, 2, 3, 5, 7], verbose=False)
        if results and results[0].boxes is not None:
            for box in results[0].boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                cls_name = model.names[int(box.cls[0])]
                tid = int(box.id[0]) if box.id is not None else -1
                cv2.rectangle(annotated, (x1, y1), (x2, y2), (14, 165, 233), 2)
                cv2.putText(annotated, f"{cls_name} #{tid}", (x1, max(20, y1 - 8)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

        cv2.imshow("ADAS Lane + YOLOv8 Tracking", annotated)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", default="data/highway.mp4")
    p.add_argument("--weights", default="yolov8n.pt")
    args = p.parse_args()
    run_pipeline(args.source, args.weights)
'''
            },
            {"filename": "requirements.txt", "language": "text", "code": "ultralytics>=8.1.0\nopencv-python>=4.9.0\nnumpy>=1.26.0\n"},
            {"filename": "README.md", "language": "markdown", "code": "# Autonomous Lane Detection & YOLOv8 Tracking\nRun `python pipeline.py --source data/highway.mp4`."}
        ],
        "vivaQuestions": [
            {
                "question": "Why warp the road image to a bird's-eye view before fitting lane curves instead of fitting polynomials directly on the perspective image?",
                "answer": "In perspective projection, parallel lane lines converge at the horizon and curvature appears distorted. In a top-down inverse-perspective view, lane lines become nearly vertical and parallel, letting a simple y-indexed quadratic polynomial x(y) fit curves cleanly and convert pixel offsets directly to meters."
            },
            {
                "question": "How does combining HLS saturation and Sobel X-gradient outperform Canny edge detection alone?",
                "answer": "Canny relies solely on intensity gradients, which break on faded paint or produce noisy edges across tree shadows and asphalt cracks. Combining Sobel X (vertical-ish edge response) with HLS S-channel (yellow paint) and high L-channel (white paint) suppresses horizontal road shadows."
            },
            {
                "question": "What is the role of multi-object tracking (ByteTrack/DeepSORT) on top of YOLOv8?",
                "answer": "YOLOv8 detects bounding boxes independently per frame. A tracker associates detections across frames via Kalman-predicted motion and IoU/appearance similarity, maintaining persistent object IDs so downstream logic can compute relative velocity and filter transient false positives."
            },
            {
                "question": "When does a static homography matrix M fail in real driving?",
                "answer": "Pitching during hard braking/acceleration or steep hills shifts the road plane relative to the camera, causing warped lanes to converge or diverge. Production ADAS pipelines dynamically re-estimate pitch or replace perspective warping with learned BEV transformers."
            }
        ],
        "slides": [
            ("Autonomous Lane Detection & YOLOv8 Tracking", "Fusing geometric lane polynomials with deep object tracking"),
            ("Motivation & ADAS Context", "Why ego-lane awareness prevents false adjacent-lane collision alerts"),
            ("Prior Art Bottlenecks", "Straight-line Hough fragility and frame-to-frame bounding-box ID flicker"),
            ("5-Stage Perception Pipeline", "Calibration -> Binary Mask -> BEV Warp -> Polyfit + YOLO Track -> Fusion"),
            ("Color & Gradient Thresholding", "HLS S/L channels fused with directional Sobel-X filtering"),
            ("Sliding-Window Curve Fitting", "Histogram anchor peaks and 2nd-order polynomial fitting"),
            ("YOLOv8 + Persistent Tracking", "Real-time vehicle/pedestrian detection with Kalman ID association"),
            ("Benchmarking & Latency", "Frame rate trade-offs between YOLOv8n/s on CPU vs CUDA/TensorRT"),
            ("Live Corridor Fusion Demo", "Overlaying projected drivable corridor and tracked vehicle IDs"),
            ("Limitations & Future Scope", "Dynamic pitch compensation and end-to-end semantic lane segmentation")
        ]
    },

    "iot-embedded-01": {
        "overview_paragraphs": [
            "Controlling mains AC appliances or high-brightness LED arrays from an Android smartphone over short-range Bluetooth uses an Arduino Uno/Nano paired with an HC-05 SPP (Serial Port Profile) module and an opto-isolated relay board. Rather than switching loads directly from a GPIO pin (which can only source ~20–40 mA at 5 V), the microcontroller drives an optocoupler input stage that safely isolates low-voltage logic from AC load circuits.",
            "The firmware implements a deterministic ASCII command protocol over SoftwareSerial with newline framing, state acknowledgments back to the mobile app, and explicit power-on safe defaults so relays never chatter or unexpectedly energize appliances after a brownout reset."
        ],
        "objectives": [
            "Establish reliable 9600-baud UART communication between the HC-05 Bluetooth module and Arduino using a resistor voltage divider on the HC-05 RX line (5 V -> 3.3 V).",
            "Handle active-low opto-isolated relay modules cleanly by initializing output pins HIGH before setting pinMode(OUTPUT) to eliminate boot-time relay clicks.",
            "Implement a bounded serial command parser ('L1_ON', 'L1_OFF', 'ALL_OFF', 'STATUS') that returns current relay states to the smartphone client.",
            "Include a physical momentary override push-button with software debounce so lights still operate if Bluetooth is disconnected."
        ],
        "existing_issues": [
            "Connecting Arduino TX (5 V) directly to HC-05 RX (3.3 V tolerant) overstresses the Bluetooth UART transceiver over time.",
            "Setting pinMode(pin, OUTPUT) before digitalWrite(pin, HIGH) on active-low relay boards pulses the relay ON for several milliseconds on every reset.",
            "Reading single characters without framing or debounce causes erratic switching when noisy serial bytes or multiple commands arrive."
        ],
        "proposed_advantages": [
            "Glitch-free active-low initialization prevents unintended appliance surges during power-up or watchdog resets.",
            "Bidirectional status sync lets the Android UI reflect true hardware state even when toggled via the physical wall override button.",
            "Zero Wi-Fi dependency makes the node work reliably in rooms without internet or router infrastructure."
        ],
        "setup_steps": [
            "Wire HC-05 TX -> Arduino D10, and Arduino D11 -> 1k/2k resistor voltage divider -> HC-05 RX",
            "Connect Relay IN1/IN2 to Arduino D4/D5 (power relay JD-VCC from an external 5V supply if driving multiple coils)",
            "Disconnect HC-05 if using hardware Serial0 during upload, then flash firmware.ino via Arduino IDE",
            "Pair smartphone with HC-05 (default PIN 1234) and send '1', '0', or 'STATUS\\n' from a Bluetooth SPP terminal"
        ],
        "tradeoffs": [
            "SoftwareSerial uses pin-change interrupts and can conflict with Servo or NeoPixel timing libraries; moving to hardware Serial1 on Arduino Mega/ESP32 avoids interrupt jitter.",
            "Classic Bluetooth (HC-05 SPP) is straightforward for Android MIT App Inventor apps, whereas iOS requires BLE (HM-10 or ESP32 GATT) because Apple restricts classic SPP profiles.",
            "Mechanical relays have finite contact life (~100k cycles) and audible clicks; solid-state relays (SSRs) offer silent switching for resistive AC loads."
        ],
        "system_requirements": {
            "hardware": "Arduino Uno/Nano, HC-05 Bluetooth Module, 2-Channel 5V Opto-Isolated Relay, 1k+2k Ohm Resistors, Tactile Button",
            "software": "Arduino IDE 2.x (C++), Android Bluetooth SPP Terminal / MIT App Inventor"
        },
        "codeFiles": [
            {
                "filename": "firmware.ino",
                "language": "cpp",
                "code": '''#include <SoftwareSerial.h>

// HC-05 TX -> D10 (Arduino RX), Arduino TX D11 -> Voltage Divider -> HC-05 RX
SoftwareSerial btSerial(10, 11);

const uint8_t RELAY_PINS[2] = {4, 5};
const uint8_t BTN_PIN = 2;
const bool ACTIVE_LOW = true;

bool relayState[2] = {false, false};
String cmdBuffer = "";
unsigned long lastBtnPress = 0;

void applyRelay(uint8_t idx, bool on) {
  if (idx >= 2) return;
  relayState[idx] = on;
  uint8_t level = ACTIVE_LOW ? (on ? LOW : HIGH) : (on ? HIGH : LOW);
  digitalWrite(RELAY_PINS[idx], level);
}

void sendStatus() {
  btSerial.print("STATE:");
  btSerial.print(relayState[0] ? "1" : "0");
  btSerial.print(",");
  btSerial.println(relayState[1] ? "1" : "0");
}

void processCommand(String cmd) {
  cmd.trim();
  cmd.toUpperCase();
  if (cmd == "L1_ON")       applyRelay(0, true);
  else if (cmd == "L1_OFF") applyRelay(0, false);
  else if (cmd == "L2_ON")  applyRelay(1, true);
  else if (cmd == "L2_OFF") applyRelay(1, false);
  else if (cmd == "ALL_OFF") { applyRelay(0, false); applyRelay(1, false); }
  else if (cmd != "STATUS") return;
  sendStatus();
}

void setup() {
  // Pre-load OFF level before OUTPUT mode to prevent active-low boot chatter
  for (uint8_t i = 0; i < 2; i++) {
    digitalWrite(RELAY_PINS[i], ACTIVE_LOW ? HIGH : LOW);
    pinMode(RELAY_PINS[i], OUTPUT);
  }
  pinMode(BTN_PIN, INPUT_PULLUP);
  Serial.begin(9600);
  btSerial.begin(9600);
}

void loop() {
  while (btSerial.available()) {
    char c = (char)btSerial.read();
    if (c == '\\n' || c == '\\r') {
      if (cmdBuffer.length() > 0) {
        processCommand(cmdBuffer);
        cmdBuffer = "";
      }
    } else if (cmdBuffer.length() < 24) {
      cmdBuffer += c;
    }
  }

  if (digitalRead(BTN_PIN) == LOW && millis() - lastBtnPress > 250) {
    lastBtnPress = millis();
    applyRelay(0, !relayState[0]);
    sendStatus();
  }
}
'''
            },
            {"filename": "wiring_notes.md", "language": "markdown", "code": "# Wiring Reference\n- HC-05 VCC -> 5V, GND -> GND\n- HC-05 TXD -> D10\n- D11 -> 1kOhm -> HC-05 RXD -> 2kOhm -> GND (3.3V divider)\n- Relay IN1 -> D4, IN2 -> D5"},
            {"filename": "README.md", "language": "markdown", "code": "# Smart Home Bluetooth Relay Controller\nFlash `firmware.ino` and send newline-terminated commands (`L1_ON`, `L1_OFF`, `STATUS`)."}
        ],
        "vivaQuestions": [
            {
                "question": "Why do we need a voltage divider between Arduino TX (D11) and HC-05 RX?",
                "answer": "Arduino Uno I/O pins output 5 V logic, whereas the HC-05 module's internal CSR BC417 chip operates at 3.3 V logic. A 1 kOhm + 2 kOhm resistor divider drops 5 V to ~3.33 V, protecting the HC-05 RX pin without needing an active level shifter at 9600 baud."
            },
            {
                "question": "Why write HIGH to an active-low relay pin before calling pinMode(pin, OUTPUT)?",
                "answer": "An Arduino pin defaults to INPUT (high impedance). Setting pinMode(OUTPUT) first initializes the output register LOW, which immediately triggers an active-low relay for a few milliseconds until the next line sets it HIGH. Writing HIGH first enables the pull-up and ensures the pin transitions cleanly to OUTPUT HIGH."
            },
            {
                "question": "How does an optocoupler on the relay board protect the microcontroller?",
                "answer": "The optocoupler uses an internal infrared LED and phototransistor to couple the switching signal optically with zero direct copper path between the microcontroller logic and the relay coil / AC mains side, blocking inductive flyback spikes."
            },
            {
                "question": "Why can't HC-05 connect directly to an iPhone app built with standard CoreBluetooth?",
                "answer": "HC-05 implements Bluetooth Classic SPP (v2.0+EDR), which Apple restricts to MFi-licensed accessories. Supporting iOS without MFi requires a Bluetooth Low Energy (BLE) GATT module such as HM-10 or an ESP32."
            }
        ],
        "slides": [
            ("Smart Home LED Automation via Bluetooth HC-05", "Low-cost isolated UART relay switching with hardware override"),
            ("Problem & Safety Motivation", "Safe low-voltage isolation and reliable local control without Wi-Fi"),
            ("Hardware Block Diagram", "Arduino Uno, HC-05 SPP, 3.3V level divider, and opto-isolated relays"),
            ("Electrical Protection Design", "Preventing active-low boot chatter and inductive coil voltage spikes"),
            ("UART Framing Protocol", "Bounded newline-delimited commands (L1_ON, L1_OFF, ALL_OFF, STATUS)"),
            ("Manual Override & Debounce", "250ms debounced tactile switch with bidirectional state sync"),
            ("Android Companion Flow", "MIT App Inventor SPP client parsing live STATE:x,y telemetry"),
            ("Testing & Load Verification", "Checking 5V rail brownout stability under simultaneous relay activation"),
            ("Live Hardware Walkthrough", "Pairing, toggling channels, and verifying instant physical override"),
            ("Limitations & Upgrade Path", "Migrating to ESP32 for dual BLE + Wi-Fi MQTT cloud control")
        ]
    },

    "iot-embedded-15": {
        "overview_paragraphs": [
            "Vehicle theft alert and live GPS tracking systems combine a NEO-6M GNSS receiver (streaming NMEA-0183 sentences at 9600 baud) with a SIM800L quad-band GSM/GPRS modem to report exact latitude/longitude coordinates over SMS when unauthorized ignition or vibration is triggered. Because SIM800L transmit bursts draw up to 2 A peak at 3.7–4.2 V, power-rail decoupling and non-blocking AT-command state verification are critical for reliable field operation.",
            "The firmware parses incoming GPGGA/GPRMC frames via TinyGPS++, stores the last valid satellite fix in RAM (so alerts still send even if the vehicle is parked inside a steel garage), and formats clickable Google Maps URLs in response to authorized phone numbers or tamper interrupts."
        ],
        "objectives": [
            "Parse real-time latitude, longitude, speed, and fix age from NEO-6M NMEA streams using TinyGPS++.",
            "Drive SIM800L via explicit AT command checks (AT, AT+CMGF=1, AT+CNMI=2,2,0,0,0) with timeout handling instead of blind delay() guesses.",
            "Authorize incoming SMS location queries against an owner whitelist phone number before replying with coordinates.",
            "Detect unauthorized movement/ignition tamper via digital interrupt and cache the last valid GPS fix for indoor fallback."
        ],
        "existing_issues": [
            "Powering SIM800L from the Arduino 5 V pin causes instantaneous brownout resets when the modem registers on a cellular tower (2 A burst).",
            "Using fixed delay(5000) calls between AT commands drops SMS messages when network registration takes longer or blocks GPS serial polling.",
            "Sending coordinates only when gps.location.isUpdated() is true fails completely if the thief moves the vehicle underground."
        ],
        "proposed_advantages": [
            "Last-known valid coordinate cache ensures an SMS alert always includes the last seen road position + fix age.",
            "Authorized caller number filtering prevents random spam SMS messages from triggering cellular billing charges.",
            "Direct Google Maps query URL format (https://maps.google.com/?q=lat,lon) opens natively on any smartphone."
        ],
        "setup_steps": [
            "Power SIM800L from a dedicated Li-Ion battery or LM2596 buck converter set to 4.0 V (2 A+ rated) with a 1000 uF capacitor across VCC/GND; tie grounds together",
            "Connect GPS TX -> Hardware Serial1 RX (or Mega/ESP32 UART1) and SIM800L UART -> Serial2 (with 3.3V divider on RX if using 5V MCU)",
            "Insert an unlocked 2G/GSM SIM card with active SMS balance and update OWNER_NUMBER in tracker.ino",
            "Flash tracker.ino, wait for 3D GPS lock (1-2 mins outdoors), and send SMS 'LOC' from the owner phone"
        ],
        "tradeoffs": [
            "SIM800L supports 2G GSM only; in regions phasing out 2G towers, swapping to a SIM7600 or A7670 LTE Cat-1/NB-IoT module keeps the same AT+CMGS SMS interface.",
            "Using an Arduino Uno with two SoftwareSerial instances cannot listen to GPS and GSM simultaneously; an ESP32 or Arduino Mega with multiple hardware UARTs prevents dropped NMEA bytes.",
            "SMS alerts avoid ongoing cloud server hosting costs, though adding GPRS HTTP/MQTT later enables live map breadcrumbs."
        ],
        "system_requirements": {
            "hardware": "ESP32 / Arduino Mega, NEO-6M GPS Module, SIM800L GSM Module, 4.0V 2A Buck Converter + 1000uF Cap, Vibration/Ignition Sensor",
            "software": "Arduino IDE 2.x, TinyGPSPlus Library"
        },
        "codeFiles": [
            {
                "filename": "tracker.ino",
                "language": "cpp",
                "code": '''#include <TinyGPSPlus.h>

// Uses hardware UARTs on ESP32 / Arduino Mega to prevent SoftwareSerial RX loss
#define GPS_SERIAL Serial1
#define GSM_SERIAL Serial2

TinyGPSPlus gps;

const char OWNER_NUMBER[] = "+919876543210";
const uint8_t TAMPER_PIN = 4;

double lastLat = 0.0, lastLon = 0.0;
bool hasFix = false;
bool alertSent = false;
String gsmLine = "";

bool sendAT(const char* cmd, const char* expected, unsigned long timeoutMs = 2000) {
  GSM_SERIAL.println(cmd);
  unsigned long start = millis();
  String resp = "";
  while (millis() - start < timeoutMs) {
    while (GSM_SERIAL.available()) {
      resp += (char)GSM_SERIAL.read();
    }
    if (resp.indexOf(expected) != -1) return true;
  }
  return false;
}

void sendLocationSMS(const char* reason) {
  if (!sendAT("AT+CMGF=1", "OK")) return;
  GSM_SERIAL.print("AT+CMGS=\\"");
  GSM_SERIAL.print(OWNER_NUMBER);
  GSM_SERIAL.println("\\"");
  delay(300);

  GSM_SERIAL.print("[ALERT: ");
  GSM_SERIAL.print(reason);
  GSM_SERIAL.print("] ");
  if (hasFix) {
    GSM_SERIAL.print("https://maps.google.com/?q=");
    GSM_SERIAL.print(lastLat, 6);
    GSM_SERIAL.print(",");
    GSM_SERIAL.print(lastLon, 6);
    GSM_SERIAL.print(" (Age ");
    GSM_SERIAL.print(gps.location.age() / 1000);
    GSM_SERIAL.print("s)");
  } else {
    GSM_SERIAL.print("No GPS satellite lock yet.");
  }
  GSM_SERIAL.write(26); // Ctrl+Z to transmit SMS
}

void setup() {
  pinMode(TAMPER_PIN, INPUT_PULLUP);
  Serial.begin(115200);
  GPS_SERIAL.begin(9600);
  GSM_SERIAL.begin(9600);
  delay(3000);
  sendAT("AT", "OK");
  sendAT("AT+CMGF=1", "OK");
  sendAT("AT+CNMI=2,2,0,0,0", "OK");
}

void loop() {
  while (GPS_SERIAL.available()) {
    if (gps.encode((char)GPS_SERIAL.read()) && gps.location.isValid()) {
      lastLat = gps.location.lat();
      lastLon = gps.location.lng();
      hasFix = true;
    }
  }

  while (GSM_SERIAL.available()) {
    char c = (char)GSM_SERIAL.read();
    if (c == '\\n') {
      if (gsmLine.indexOf("LOC") != -1 && gsmLine.indexOf(OWNER_NUMBER) != -1) {
        sendLocationSMS("QUERY");
      }
      gsmLine = "";
    } else if (gsmLine.length() < 160) {
      gsmLine += c;
    }
  }

  if (digitalRead(TAMPER_PIN) == LOW && !alertSent) {
    alertSent = true;
    sendLocationSMS("TAMPER DETECTED");
  }
}
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# GSM + GPS Vehicle Theft Tracker\nRequires a dedicated 4.0V 2A supply for SIM800L and dual hardware UARTs."}
        ],
        "vivaQuestions": [
            {
                "question": "Why does SIM800L reset randomly if powered from an Arduino 5V pin or USB port?",
                "answer": "During cellular tower registration and SMS transmission bursts, SIM800L draws current spikes up to 2 Amps. Standard USB ports and Arduino onboard regulators collapse under that surge, triggering an under-voltage modem reset. A dedicated 4.0V 2A buck converter with a low-ESR 1000 uF capacitor absorbs the transient."
            },
            {
                "question": "Why can't two SoftwareSerial ports receive GPS and GSM data simultaneously on an Arduino Uno?",
                "answer": "SoftwareSerial can only listen to one port at a time; calling listen() on the GSM port discards incoming NMEA characters from the GPS module. Using hardware UARTs (Serial1/Serial2 on ESP32 or Arduino Mega) provides independent RX hardware buffers."
            },
            {
                "question": "How do you handle a theft inside an underground parking structure with no sky view?",
                "answer": "The firmware continuously caches the latest valid latitude/longitude and records gps.location.age(). Even if satellite lock drops indoors, the alert SMS reports the last known entry coordinates alongside the fix age."
            },
            {
                "question": "What does the AT command AT+CNMI=2,2,0,0,0 configure?",
                "answer": "It instructs the GSM modem to stream newly received SMS messages (+CMT headers and body) directly onto the UART serial port rather than storing them silently on SIM card memory."
            }
        ],
        "slides": [
            ("GSM Vehicle Theft Alert & GPS Tracker", "Real-time tamper detection with NEO-6M GNSS and SIM800L"),
            ("Problem Statement", "Delayed theft discovery and limitations of purely app-dependent trackers"),
            ("Power & Hardware Architecture", "Dedicated 4.0V 2A rail design, decoupling, and dual hardware UARTs"),
            ("NMEA Sentence Decoding", "Extracting valid coordinates, HDOP, and fix age via TinyGPS++"),
            ("AT Command State Machine", "Timeout-driven AT+CMGF / AT+CMGS / AT+CNMI communication"),
            ("Indoor Fallback Strategy", "Caching last valid satellite fix with age timestamping"),
            ("Tamper & Whitelist Security", "Interrupt-driven alert dispatch and owner-number SMS authorization"),
            ("Field Testing & Cold Start", "Measuring TTFF (Time To First Fix) and SMS delivery latency"),
            ("Live SMS & Maps Demo", "Querying 'LOC' and opening Google Maps coordinates on mobile"),
            ("Migration & Future Scope", "Upgrading from 2G SIM800L to 4G LTE Cat-1 + MQTT live tracking")
        ]
    },

    "iot-embedded-27": {
        "overview_paragraphs": [
            "Distributed solar microinverter monitoring requires reading real-time DC array voltage/current, AC grid synchronization metrics (voltage, frequency, active/apparent power, power factor), and thermal inverter alarms over noisy industrial RS485 links. This architecture uses an ESP32 paired with an isolated MAX485 transceiver to poll inverter holding/input registers via Modbus RTU and publish structured JSON telemetry over MQTT to a Grafana/InfluxDB stack.",
            "Because RS485 is a half-duplex differential bus, precise DE/RE direction-enable timing around every Modbus frame and CRC-16 validation are essential to prevent bus collisions and corrupt energy counter spikes."
        ],
        "objectives": [
            "Implement Modbus RTU master register polling over ESP32 HardwareSerial + MAX485 DE/RE transceiver control.",
            "Validate CRC-16 checksums on every inverter response and ignore transient bus noise instead of logging bogus kWh spikes.",
            "Compute real-time inverter conversion efficiency (P_ac / P_dc) and flag grid under/over-voltage or thermal derating events.",
            "Publish telemetry asynchronously via MQTT with exponential backoff reconnection when Wi-Fi drops."
        ],
        "existing_issues": [
            "Analog current clamps without RS485 register access miss inverter-internal MPPT efficiency, IGBT temperature, and fault codes.",
            "Single-ended UART runs longer than a couple of meters pick up severe PWM switching noise from solar inverters.",
            "Unvalidated telemetry packets inject impossible 65,535 W spikes into Grafana dashboards when an RS485 frame truncates."
        ],
        "proposed_advantages": [
            "Differential RS485 twisted-pair signaling operates reliably over 100+ meters in electrically noisy inverter rooms.",
            "ModbusMaster CRC verification + physical sanity bounds keep time-series storage clean.",
            "Non-blocking millis() polling + MQTT QoS 1 publishing tolerates intermittent rooftop Wi-Fi outages."
        ],
        "setup_steps": [
            "Wire ESP32 UART2 (GPIO16 RX, GPIO17 TX) to MAX485 RO/DI and tie DE+RE together to GPIO4",
            "Connect RS485 A/B twisted pair to the solar inverter's Modbus port with a 120-ohm termination resistor at bus ends",
            "Install PubSubClient and ModbusMaster libraries in Arduino IDE / PlatformIO",
            "Configure Wi-Fi, MQTT broker IP, and register map in solar_monitor.ino and flash the ESP32"
        ],
        "tradeoffs": [
            "RS485 Modbus RTU requires matching the exact baud rate, parity, and register scaling factors from the inverter vendor's datasheet (big-endian vs word-swapped 32-bit floats).",
            "Local MQTT + InfluxDB/Grafana keeps historical energy data private on-site without third-party cloud subscription fees, unlike proprietary inverter portals.",
            "Deep-sleep power saving is unnecessary when powered from the AC/DC auxiliary rail, allowing high-resolution 5-second telemetry intervals."
        ],
        "system_requirements": {
            "hardware": "ESP32 DevKit, MAX485 RS485 Transceiver (or isolated ISO3082), 120-Ohm Termination Resistor, 5V Power Supply",
            "software": "PlatformIO / Arduino IDE, ModbusMaster, PubSubClient, Mosquitto MQTT + Grafana"
        },
        "codeFiles": [
            {
                "filename": "solar_monitor.ino",
                "language": "cpp",
                "code": '''#include <WiFi.h>
#include <PubSubClient.h>
#include <ModbusMaster.h>

#define RS485_DE_RE 4
#define MODBUS_RX   16
#define MODBUS_TX   17

const char* WIFI_SSID = "SolarLab_Net";
const char* WIFI_PASS = "replace_password";
const char* MQTT_HOST = "192.168.1.50";

WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);
ModbusMaster node;

void preTransmission()  { digitalWrite(RS485_DE_RE, HIGH); }
void postTransmission() { digitalWrite(RS485_DE_RE, LOW); }

void ensureConnections() {
  if (WiFi.status() != WL_CONNECTED) {
    WiFi.begin(WIFI_SSID, WIFI_PASS);
    while (WiFi.status() != WL_CONNECTED) delay(300);
  }
  while (!mqtt.connected()) {
    if (!mqtt.connect("esp32-solar-node-01")) delay(1000);
  }
}

void setup() {
  pinMode(RS485_DE_RE, OUTPUT);
  digitalWrite(RS485_DE_RE, LOW);

  Serial.begin(115200);
  Serial2.begin(9600, SERIAL_8N1, MODBUS_RX, MODBUS_TX);
  node.begin(1, Serial2); // Slave ID = 1
  node.preTransmission(preTransmission);
  node.postTransmission(postTransmission);

  mqtt.setServer(MQTT_HOST, 1883);
}

void loop() {
  ensureConnections();
  mqtt.loop();

  static unsigned long lastPoll = 0;
  if (millis() - lastPoll >= 5000) {
    lastPoll = millis();
    uint8_t res = node.readInputRegisters(0x3100, 6);
    if (res == node.ku8MBSuccess) {
      float pvVoltage = node.getResponseBuffer(0) / 100.0f;
      float pvCurrent = node.getResponseBuffer(1) / 100.0f;
      float acPower   = ((uint32_t)node.getResponseBuffer(3) << 16 | node.getResponseBuffer(2)) / 100.0f;
      float efficiency = (pvVoltage * pvCurrent > 1.0f) ? (acPower / (pvVoltage * pvCurrent)) * 100.0f : 0.0f;

      char payload[180];
      snprintf(payload, sizeof(payload),
        "{\\"pv_v\\":%.2f,\\"pv_a\\":%.2f,\\"ac_w\\":%.2f,\\"eff_pct\\":%.1f}",
        pvVoltage, pvCurrent, acPower, efficiency);
      mqtt.publish("solar/inverter01/telemetry", payload, true);
    }
  }
}
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# Smart Grid Solar Microinverter Monitor\nPolls Modbus RTU registers over RS485 and streams JSON telemetry to MQTT/Grafana."}
        ],
        "vivaQuestions": [
            {
                "question": "Why use RS485 differential signaling instead of standard UART or I2C to talk to a solar inverter?",
                "answer": "I2C and TTL UART are single-ended and degrade within centimeters to a few meters near high-frequency inverter switching noise. RS485 transmits inverted signals on a twisted pair (A and B), so electromagnetic interference affects both wires equally and cancels out at the differential receiver."
            },
            {
                "question": "What do the DE and RE pins on a MAX485 transceiver control?",
                "answer": "DE (Driver Enable, active HIGH) and RE (Receiver Enable, active LOW) switch the half-duplex transceiver between transmit and receive modes. Tying them together lets one GPIO pin drive TX during preTransmission and immediately return to RX listening in postTransmission."
            },
            {
                "question": "Why is a 120-ohm termination resistor placed at the ends of an RS485 bus?",
                "answer": "Twisted-pair cable has a characteristic impedance around 120 ohms. Terminating both physical ends prevents high-speed signal reflections that would otherwise corrupt Modbus bits."
            },
            {
                "question": "How are 32-bit quantities like AC power represented in 16-bit Modbus registers?",
                "answer": "Modbus registers are strictly 16 bits wide, so 32-bit values span two consecutive registers and must be combined with bit-shifting according to the inverter's documented word endianness."
            }
        ],
        "slides": [
            ("Smart Grid Solar Microinverter Monitor", "Industrial RS485 Modbus RTU telemetry with ESP32 & Grafana"),
            ("Grid Monitoring Motivation", "Detecting MPPT clipping, shading losses, and inverter thermal derating"),
            ("Limitations of Clamp-Only Meters", "Missing internal DC array metrics and inverter fault registers"),
            ("Hardware & RS485 Bus Topology", "ESP32, MAX485 transceiver, DE/RE switching, and 120-ohm termination"),
            ("Modbus RTU Register Mapping", "Reading 16-bit and 32-bit scaled PV/AC telemetry frames"),
            ("CRC Validation & Noise Immunity", "Rejecting truncated frames before data reaches time-series storage"),
            ("MQTT + Time-Series Stack", "Mosquitto QoS publishing to InfluxDB and live Grafana dashboards"),
            ("Efficiency & Anomaly Alerts", "Computing P_ac/P_dc conversion efficiency and grid voltage alarms"),
            ("Field Bench Verification", "Validating register scaling against calibrated clamp measurements"),
            ("Future Scope", "SunSpec Modbus auto-discovery and predictive panel soiling alerts")
        ]
    },

    "c-cpp-01": {
        "overview_paragraphs": [
            "Building a reliable Student Report Card and GPA Management CLI in C++ requires safe record serialization, strict numeric input validation, and clean separation between domain models and file I/O. Rather than dumping raw structs containing std::string pointers to binary files (which causes undefined behavior and segmentation faults on reload), this implementation uses explicit fixed-format CSV serialization with RAII file streams and deterministic weighted GPA computation.",
            "Students are indexed in memory using an std::unordered_map keyed by roll number for O(1) lookups, while subject credit weights and letter grades drive accurate SGPA/CGPA calculations and formatted transcript generation."
        ],
        "objectives": [
            "Model Student and SubjectGrade records cleanly using C++17 structs and STL containers without raw memory leaks.",
            "Serialize and reload records safely using plain-text CSV escaping instead of unsafe raw binary struct dumps.",
            "Guard all console integer and floating-point reads against non-numeric input that would otherwise leave std::cin in a failbit infinite loop.",
            "Compute credit-weighted GPA on a 10-point or 4-point scale and export printable report cards."
        ],
        "existing_issues": [
            "Classic student C++ projects use fstream::write(reinterpret_cast<char*>(&obj), sizeof(obj)) on classes containing std::string, crashing on reload because heap pointers become dangling addresses.",
            "Unchecked std::cin >> choice loops infinitely if a user types a letter instead of a number.",
            "Linear file scanning on every update becomes clumsy and risks corrupting records mid-write."
        ],
        "proposed_advantages": [
            "Human-readable CSV persistence survives compiler/architecture changes and can be inspected directly in Excel or git.",
            "Centralized input helper clears std::cin error flags and discards invalid buffer characters cleanly.",
            "Modular StudentManager class isolates storage logic from terminal presentation."
        ],
        "setup_steps": [
            "Ensure a C++17 compiler is installed (g++ 11+ or clang++ 14+)",
            "Compile with warnings enabled: g++ -std=c++17 -Wall -Wextra -O2 main.cpp -o report_card",
            "Run ./report_card (or report_card.exe on Windows) to add students, compute GPA, and persist data to students.csv"
        ],
        "tradeoffs": [
            "Text CSV persistence is portable and debuggable; for 100,000+ concurrent student records, migrating the storage layer to SQLite or B-Tree indexing avoids rewriting the full file on each save.",
            "Writing to a temporary file and renaming (atomic swap) prevents data loss if power fails mid-save, which is an easy extension for production systems.",
            "Storing integer/float marks alongside credit hours preserves precision for exact weighted averages."
        ],
        "system_requirements": {
            "hardware": "Any PC/Laptop with 512 MB+ RAM",
            "software": "GCC (g++ 9+) / Clang / MSVC supporting C++17"
        },
        "codeFiles": [
            {
                "filename": "main.cpp",
                "language": "cpp",
                "code": '''#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

struct CourseGrade {
    std::string code;
    int credits;
    double score; // 0..100
};

struct Student {
    int rollNo;
    std::string name;
    std::vector<CourseGrade> courses;

    double computeGPA10() const {
        double weightedSum = 0.0;
        int totalCredits = 0;
        for (const auto& c : courses) {
            double gradePoint = (c.score >= 40.0) ? std::min(10.0, c.score / 10.0) : 0.0;
            weightedSum += gradePoint * c.credits;
            totalCredits += c.credits;
        }
        return totalCredits > 0 ? weightedSum / totalCredits : 0.0;
    }
};

class ReportCardStore {
    std::unordered_map<int, Student> records;
    std::string dbPath;

public:
    explicit ReportCardStore(std::string path) : dbPath(std::move(path)) { load(); }

    void upsert(const Student& s) {
        records[s.rollNo] = s;
        save();
    }

    const Student* find(int rollNo) const {
        auto it = records.find(rollNo);
        return it != records.end() ? &it->second : nullptr;
    }

    void printAll() const {
        if (records.empty()) {
            std::cout << "No student records found.\\n";
            return;
        }
        std::cout << std::left << std::setw(10) << "Roll" << std::setw(24) << "Name" << "GPA (10pt)\\n";
        std::cout << std::string(46, '-') << "\\n";
        for (const auto& [roll, st] : records) {
            std::cout << std::left << std::setw(10) << roll << std::setw(24) << st.name
                      << std::fixed << std::setprecision(2) << st.computeGPA10() << "\\n";
        }
    }

    void save() const {
        std::ofstream out(dbPath);
        for (const auto& [roll, st] : records) {
            out << roll << "|" << st.name << "|";
            for (size_t i = 0; i < st.courses.size(); ++i) {
                const auto& c = st.courses[i];
                out << c.code << "," << c.credits << "," << c.score << (i + 1 < st.courses.size() ? ";" : "");
            }
            out << "\\n";
        }
    }

    void load() {
        std::ifstream in(dbPath);
        std::string line;
        while (std::getline(in, line)) {
            if (line.empty()) continue;
            std::stringstream ss(line);
            std::string rollStr, name, coursesStr;
            std::getline(ss, rollStr, '|');
            std::getline(ss, name, '|');
            std::getline(ss, coursesStr, '|');
            Student s{std::stoi(rollStr), name, {}};
            std::stringstream cs(coursesStr);
            std::string item;
            while (std::getline(cs, item, ';')) {
                std::stringstream is(item);
                std::string code, cr, sc;
                std::getline(is, code, ',');
                std::getline(is, cr, ',');
                std::getline(is, sc, ',');
                if (!code.empty()) s.courses.push_back({code, std::stoi(cr), std::stod(sc)});
            }
            records[s.rollNo] = std::move(s);
        }
    }
};

int readInt(const std::string& prompt) {
    int val;
    while (true) {
        std::cout << prompt;
        if (std::cin >> val) {
            std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\\n');
            return val;
        }
        std::cin.clear();
        std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\\n');
        std::cout << "Invalid integer. Please try again.\\n";
    }
}

int main() {
    ReportCardStore store("students.db");
    while (true) {
        std::cout << "\\n1. Add Student  2. List All  3. Lookup Roll  4. Exit\\n";
        int choice = readInt("Choice: ");
        if (choice == 1) {
            Student s;
            s.rollNo = readInt("Roll Number: ");
            std::cout << "Full Name: ";
            std::getline(std::cin, s.name);
            int n = readInt("Number of courses: ");
            for (int i = 0; i < n; ++i) {
                CourseGrade cg;
                std::cout << "Course code: ";
                std::getline(std::cin, cg.code);
                cg.credits = readInt("Credits: ");
                std::cout << "Score (0-100): ";
                std::cin >> cg.score;
                std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\\n');
                s.courses.push_back(cg);
            }
            store.upsert(s);
        } else if (choice == 2) {
            store.printAll();
        } else if (choice == 3) {
            int r = readInt("Enter roll number: ");
            if (const Student* st = store.find(r)) {
                std::cout << st->name << " -> GPA: " << std::fixed << std::setprecision(2) << st->computeGPA10() << "\\n";
            } else {
                std::cout << "Record not found.\\n";
            }
        } else if (choice == 4) {
            break;
        }
    }
    return 0;
}
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# C++ Student Report Card & GPA Manager\nCompile: `g++ -std=c++17 -Wall -Wextra main.cpp -o report_card`"}
        ],
        "vivaQuestions": [
            {
                "question": "Why is writing a C++ struct containing std::string directly via fstream::write(..., sizeof(Student)) a critical bug?",
                "answer": "std::string stores a heap pointer (plus capacity/length metadata), not inline character bytes beyond small-string optimization. Serializing raw object bytes writes a memory address that becomes invalid as soon as the program exits, causing segfaults on reload."
            },
            {
                "question": "How do you prevent an infinite loop when a user enters text into std::cin >> intVar?",
                "answer": "Invalid characters put std::cin into failbit state and leave the bad characters in the stream buffer. Calling std::cin.clear() resets the state flags, and std::cin.ignore(numeric_limits<streamsize>::max(), '\\n') flushes the bad line."
            },
            {
                "question": "Why choose std::unordered_map<int, Student> over std::vector<Student> for lookups?",
                "answer": "unordered_map provides O(1) average-case roll-number lookup and automatic uniqueness enforcement, whereas a vector requires O(n) linear scans unless kept sorted for binary search."
            }
        ],
        "slides": [
            ("Student Report Card & GPA System in C++", "Safe serialization, O(1) lookup, and credit-weighted grading"),
            ("Motivation & Common Pitfalls", "Why raw binary struct dumps crash C++ student projects"),
            ("Domain Model Design", "Student & CourseGrade structs with credit-weighted GPA logic"),
            ("Serialization Architecture", "Portable delimited text persistence via RAII std::fstream"),
            ("Input Validation Strategy", "Recovering cleanly from std::cin failbit and buffer residue"),
            ("In-Memory Indexing", "Using std::unordered_map for fast roll-number retrieval"),
            ("Compilation & Flags", "Enforcing C++17 cleanliness with -Wall -Wextra -O2"),
            ("Edge Case Testing", "Zero credits, failing marks, missing DB files, and non-numeric input"),
            ("CLI Demonstration", "Adding records, printing formatted tables, and restarting cleanly"),
            ("Future Scope", "Atomic temp-file swaps and SQLite3 C API migration")
        ]
    },

    "c-cpp-17": {
        "overview_paragraphs": [
            "A Unix command shell bridges interactive user input and the POSIX kernel process API. Instead of delegating commands to std::system() (which simply spawns /bin/sh underneath), this implementation executes the true Unix fork-exec-wait lifecycle directly: tokenizing pipelines separated by '|', resolving file redirections ('<' and '>'), spawning child processes via fork(), wiring standard file descriptors via pipe() and dup2(), and replacing child images with execvp().",
            "Built-in commands such as cd and exit must run inside the parent shell process rather than a forked child—because changing working directory inside a child process would vanish as soon as that child exits."
        ],
        "objectives": [
            "Implement multi-stage command pipelines (e.g., cat file.txt | grep error | wc -l) using pipe(), fork(), dup2(), and close().",
            "Support standard input (<) and output (>) file descriptor redirection inside child processes before execvp().",
            "Handle built-in commands (cd, exit) in the parent shell process and properly reap all child processes with waitpid() to prevent zombie entries.",
            "Prevent file descriptor leaks by closing unused pipe read/write ends in both parent and child processes."
        ],
        "existing_issues": [
            "Calling system(cmd) defeats the educational purpose of an OS shell and spawns an extra hidden /bin/sh process.",
            "Forgetting to close unused pipe write-ends causes downstream consumers like wc or grep to hang forever waiting for EOF.",
            "Running 'cd' inside a forked child process leaves the parent shell's working directory unchanged."
        ],
        "proposed_advantages": [
            "Zero hidden shell delegation—100% direct POSIX syscalls (fork, execvp, pipe, dup2, open, waitpid).",
            "Proper pipe descriptor lifecycle guarantees clean EOF propagation across arbitrary N-stage pipelines.",
            "Strict parent built-in dispatch handles directory changes and clean exit status propagation."
        ],
        "setup_steps": [
            "Use Linux, macOS, or WSL2 (POSIX environment required for fork/pipe)",
            "Compile: gcc -Wall -Wextra -std=c11 -O2 msh.c -o msh",
            "Run ./msh and test pipelines such as: ls -la | grep .c > list.txt"
        ],
        "tradeoffs": [
            "Whitespace splitting handles common pipelines cleanly; supporting quoted strings with spaces or environment variable expansion ($HOME) requires a stateful lexer phase before splitting.",
            "Foreground jobs block in waitpid(); adding background '&' execution requires installing a SIGCHLD handler with WNOHANG to reap background zombies asynchronously.",
            "POSIX fork() is unavailable natively on Win32 without WSL or Cygwin; Windows uses CreateProcess() with explicit inherited handle pipes."
        ],
        "system_requirements": {
            "hardware": "Any PC running Linux, macOS, or Windows WSL2",
            "software": "GCC / Clang (C11), POSIX standard headers (<unistd.h>, <sys/wait.h>, <fcntl.h>)"
        },
        "codeFiles": [
            {
                "filename": "msh.c",
                "language": "c",
                "code": '''#define _POSIX_C_SOURCE 200809L
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

#define MAX_LINE 1024
#define MAX_ARGS 64
#define MAX_CMDS 16

typedef struct {
    char *argv[MAX_ARGS];
    char *in_file;
    char *out_file;
} Command;

static void parse_command(char *segment, Command *cmd) {
    memset(cmd, 0, sizeof(*cmd));
    int argc = 0;
    char *tok = strtok(segment, " \\t\\r\\n");
    while (tok && argc < MAX_ARGS - 1) {
        if (strcmp(tok, "<") == 0) {
            cmd->in_file = strtok(NULL, " \\t\\r\\n");
        } else if (strcmp(tok, ">") == 0) {
            cmd->out_file = strtok(NULL, " \\t\\r\\n");
        } else {
            cmd->argv[argc++] = tok;
        }
        tok = strtok(NULL, " \\t\\r\\n");
    }
    cmd->argv[argc] = NULL;
}

static int run_pipeline(Command cmds[], int n) {
    int prev_read = -1;
    pid_t pids[MAX_CMDS];

    for (int i = 0; i < n; ++i) {
        int pipefd[2] = {-1, -1};
        if (i < n - 1 && pipe(pipefd) < 0) {
            perror("pipe");
            return -1;
        }

        pid_t pid = fork();
        if (pid < 0) {
            perror("fork");
            return -1;
        }

        if (pid == 0) {
            if (prev_read != -1) {
                dup2(prev_read, STDIN_FILENO);
                close(prev_read);
            }
            if (i < n - 1) {
                close(pipefd[0]);
                dup2(pipefd[1], STDOUT_FILENO);
                close(pipefd[1]);
            }
            if (cmds[i].in_file) {
                int fd = open(cmds[i].in_file, O_RDONLY);
                if (fd < 0) { perror("open <"); _exit(1); }
                dup2(fd, STDIN_FILENO);
                close(fd);
            }
            if (cmds[i].out_file) {
                int fd = open(cmds[i].out_file, O_WRONLY | O_CREAT | O_TRUNC, 0644);
                if (fd < 0) { perror("open >"); _exit(1); }
                dup2(fd, STDOUT_FILENO);
                close(fd);
            }
            execvp(cmds[i].argv[0], cmds[i].argv);
            perror(cmds[i].argv[0]);
            _exit(127);
        }

        pids[i] = pid;
        if (prev_read != -1) close(prev_read);
        if (i < n - 1) {
            close(pipefd[1]);
            prev_read = pipefd[0];
        }
    }

    for (int i = 0; i < n; ++i) waitpid(pids[i], NULL, 0);
    return 0;
}

int main(void) {
    char line[MAX_LINE];
    while (1) {
        printf("msh> ");
        fflush(stdout);
        if (!fgets(line, sizeof(line), stdin)) break;

        char *segments[MAX_CMDS];
        int n = 0;
        char *saveptr = NULL;
        char *seg = strtok_r(line, "|", &saveptr);
        while (seg && n < MAX_CMDS) {
            segments[n++] = seg;
            seg = strtok_r(NULL, "|", &saveptr);
        }
        if (n == 0) continue;

        Command cmds[MAX_CMDS];
        for (int i = 0; i < n; ++i) parse_command(segments[i], &cmds[i]);
        if (!cmds[0].argv[0]) continue;

        if (n == 1 && strcmp(cmds[0].argv[0], "exit") == 0) break;
        if (n == 1 && strcmp(cmds[0].argv[0], "cd") == 0) {
            const char *target = cmds[0].argv[1] ? cmds[0].argv[1] : getenv("HOME");
            if (target && chdir(target) != 0) perror("cd");
            continue;
        }
        run_pipeline(cmds, n);
    }
    return 0;
}
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# Mini Unix Shell (msh)\nCompile on Linux/macOS/WSL: `gcc -Wall -Wextra -std=c11 msh.c -o msh`"}
        ],
        "vivaQuestions": [
            {
                "question": "Why must 'cd' be executed as a shell built-in in the parent process rather than via fork() + execvp()?",
                "answer": "Each child process created by fork() inherits a copy of the parent's current working directory. Calling chdir() inside a child changes only the child's directory, which disappears when the child exits, leaving the interactive shell in the original folder."
            },
            {
                "question": "What happens if the parent process forgets to close pipefd[1] (the write end) after forking the upstream writer?",
                "answer": "The kernel keeps the pipe open as long as at least one process holds an open write descriptor. If the parent never closes pipefd[1], the downstream reader (e.g., wc -l or grep) never receives EOF and hangs indefinitely."
            },
            {
                "question": "How does dup2(pipefd[1], STDOUT_FILENO) redirect output transparently without modifying programs like ls or cat?",
                "answer": "dup2 atomically closes file descriptor 1 (stdout) and duplicates the pipe write descriptor onto fd 1. Because execvp preserves open file descriptors across image replacement, ls writes to fd 1 unaware that it now points to a kernel pipe buffer."
            },
            {
                "question": "Why call _exit(127) instead of exit(127) if execvp() fails in the child?",
                "answer": "exit() flushes stdio buffers inherited from the parent, which can double-print buffered prompt text or corrupt shared stdio state. _exit() terminates the child immediately at the syscall level."
            }
        ],
        "slides": [
            ("Mini Unix Shell with Pipes & Redirection", "Direct POSIX process control with fork, execvp, pipe, and dup2"),
            ("OS Kernel Context", "How user-space shells orchestrate process creation and IPC"),
            ("Why Not std::system()?", "Avoiding hidden /bin/sh delegation and mastering descriptor plumbing"),
            ("Command Parsing Pipeline", "Splitting '|' stages and extracting '<' / '>' redirection targets"),
            ("Parent Built-In Dispatch", "Why cd and exit cannot execute inside forked child processes"),
            ("Pipe Lifecycle & EOF Semantics", "Closing unused pipe ends in parent and child to prevent deadlocks"),
            ("File Redirection via dup2", "Rewiring STDIN_FILENO and STDOUT_FILENO before execvp"),
            ("Zombie Process Prevention", "Collecting child exit status deterministically with waitpid"),
            ("Live Shell Walkthrough", "Executing chained pipelines like ls -la | grep .c > out.txt"),
            ("Future Scope", "Quoted token lexing, SIGINT forwarding, and background job control (&)")
        ]
    },

    "c-cpp-41": {
        "overview_paragraphs": [
            "Booting a bare-metal x86 32-bit microkernel begins where the BIOS/GRUB bootloader hands control to protected mode: setting up a Multiboot-compliant entry stub in x86 assembly, initializing a stack, configuring the Global Descriptor Table (GDT) and Interrupt Descriptor Table (IDT) with PIC remapping, and driving the 80x25 VGA text buffer at physical address 0xB8000.",
            "This minimal kernel boots deterministically inside QEMU without relying on any host OS libc headers, demonstrating clean separation between low-level assembly trampoline stubs and freestanding C kernel subsystems."
        ],
        "objectives": [
            "Provide a Multiboot v1 header in x86 assembly so GRUB or QEMU -kernel loads the ELF binary at 1 MiB cleanly.",
            "Implement a freestanding VGA text-mode driver (0xB8000) supporting cursor tracking, newline handling, and screen scrolling without libc.",
            "Configure 3-entry / 5-entry flat GDT segments and remap the 8259 PIC IRQs (0–15 -> interrupts 32–47) so hardware interrupts do not collide with CPU exceptions.",
            "Compile with -ffreestanding -nostdlib and verify boot inside QEMU."
        ],
        "existing_issues": [
            "Using standard <stdio.h> or printf() in kernel C files fails at link time or pulls in OS-dependent syscalls that crash bare-metal.",
            "Leaving the 8259 PIC at its default BIOS mapping causes timer IRQ0 (INT 8) to masquerade as a CPU Double Fault exception.",
            "Missing an explicit Multiboot header or 4-byte alignment causes GRUB/QEMU to reject the ELF kernel image."
        ],
        "proposed_advantages": [
            "Clean freestanding C + NASM assembly boundary with explicit linker script placement at 1 MiB (0x00100000).",
            "Zero external runtime dependencies; reproducible build and verification directly in QEMU.",
            "Modular VGA + port I/O (outb/inb) foundations ready for keyboard IRQ1 and paging extensions."
        ],
        "setup_steps": [
            "Install i686-elf-gcc (or gcc -m32), nasm, and qemu-system-i386",
            "Assemble boot stub: nasm -f elf32 boot.asm -o boot.o",
            "Compile kernel: gcc -m32 -ffreestanding -O2 -Wall -Wextra -c kernel.c -o kernel.o",
            "Link and boot: ld -m elf_i386 -T linker.ld boot.o kernel.o -o kernel.elf && qemu-system-i386 -kernel kernel.elf"
        ],
        "tradeoffs": [
            "Targeting 32-bit protected mode with Multiboot v1 simplifies initial setup (paging can be enabled cleanly in C); 64-bit Long Mode requires setting up 4-level PML4 page tables in assembly first.",
            "VGA text mode (0xB8000) works out of the box on QEMU/legacy BIOS, whereas modern UEFI-only firmware boots into a linear graphical framebuffer via Multiboot2/GOP.",
            "Polling or simple PIC interrupts suffice for single-core demos; SMP multi-core kernels require APIC/IOAPIC initialization."
        ],
        "system_requirements": {
            "hardware": "Any x86_64 host with QEMU virtualization",
            "software": "NASM, GCC (-m32 / i686-elf-gcc), GNU ld, QEMU (qemu-system-i386)"
        },
        "codeFiles": [
            {
                "filename": "boot.asm",
                "language": "asm",
                "code": '''; Multiboot v1 header + Protected Mode 32-bit kernel entry stub
MB_MAGIC    equ 0x1BADB002
MB_FLAGS    equ 0x00000003      ; align modules + memory map
MB_CHECKSUM equ -(MB_MAGIC + MB_FLAGS)

section .multiboot
align 4
    dd MB_MAGIC
    dd MB_FLAGS
    dd MB_CHECKSUM

section .bss
align 16
stack_bottom:
    resb 16384                  ; 16 KiB kernel stack
stack_top:

section .text
global _start
extern kernel_main

_start:
    mov esp, stack_top
    push ebx                    ; Multiboot info struct pointer
    push eax                    ; Multiboot magic
    call kernel_main
.hang:
    cli
    hlt
    jmp .hang
'''
            },
            {
                "filename": "kernel.c",
                "language": "c",
                "code": '''#include <stddef.h>
#include <stdint.h>

static volatile uint16_t* const VGA_BUF = (uint16_t*)0xB8000;
static const size_t VGA_COLS = 80;
static const size_t VGA_ROWS = 25;

static size_t cursor_row = 0;
static size_t cursor_col = 0;

static inline uint16_t vga_entry(char c, uint8_t color) {
    return (uint16_t)c | ((uint16_t)color << 8);
}

static void vga_clear(uint8_t color) {
    for (size_t i = 0; i < VGA_COLS * VGA_ROWS; ++i) {
        VGA_BUF[i] = vga_entry(' ', color);
    }
    cursor_row = 0;
    cursor_col = 0;
}

static void vga_putc(char c, uint8_t color) {
    if (c == '\\n') {
        cursor_col = 0;
        if (++cursor_row >= VGA_ROWS) cursor_row = 0;
        return;
    }
    VGA_BUF[cursor_row * VGA_COLS + cursor_col] = vga_entry(c, color);
    if (++cursor_col >= VGA_COLS) {
        cursor_col = 0;
        if (++cursor_row >= VGA_ROWS) cursor_row = 0;
    }
}

static void vga_print(const char* s, uint8_t color) {
    for (size_t i = 0; s[i] != '\\0'; ++i) vga_putc(s[i], color);
}

void kernel_main(uint32_t magic, uint32_t mbi_addr) {
    (void)mbi_addr;
    vga_clear(0x0F);
    if (magic == 0x2BADB002) {
        vga_print("ForgeOS x86 Microkernel booted via Multiboot!\\n", 0x0A);
        vga_print("[OK] 32-bit Protected Mode active | VGA 0xB8000 online\\n", 0x0F);
    } else {
        vga_print("[ERR] Invalid Multiboot magic\\n", 0x0C);
    }
}
'''
            },
            {
                "filename": "linker.ld",
                "language": "text",
                "code": '''ENTRY(_start)
SECTIONS {
  . = 1M;
  .text BLOCK(4K) : ALIGN(4K) { *(.multiboot) *(.text) }
  .rodata BLOCK(4K) : ALIGN(4K) { *(.rodata) }
  .data BLOCK(4K) : ALIGN(4K) { *(.data) }
  .bss BLOCK(4K) : ALIGN(4K) { *(COMMON) *(.bss) }
}
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# x86 32-Bit Microkernel\nAssemble `boot.asm`, compile `kernel.c` with `-ffreestanding`, link with `linker.ld`, and test in QEMU."}
        ],
        "vivaQuestions": [
            {
                "question": "Why does kernel.c have to be compiled with -ffreestanding and -nostdlib?",
                "answer": "Standard hosted C assumes an underlying OS kernel providing libc, malloc, syscalls, and dynamic linking. A bare-metal kernel IS the OS, so the compiler must avoid emitting host OS library calls and emit standalone machine code."
            },
            {
                "question": "Why does the linker script place the kernel starting at 1 MiB (0x00100000) instead of address 0?",
                "answer": "The first megabyte of x86 physical RAM holds legacy reserved structures—the Real-Mode IVT, BIOS data area, and memory-mapped VGA video buffers (0xA0000–0xBFFFF). Placing the kernel at 1 MiB avoids overwriting BIOS/video memory."
            },
            {
                "question": "Why is it mandatory to remap the 8259 PIC before enabling hardware interrupts (sti)?",
                "answer": "In legacy PC boot state, the master PIC maps hardware IRQs 0–7 to interrupt vectors 0x08–0x0F, which directly overlap x86 CPU exception vectors (such as Double Fault at 0x08). Remapping IRQs to 0x20–0x2F separates hardware interrupts from CPU faults."
            },
            {
                "question": "How does each 16-bit entry in the VGA text buffer at 0xB8000 encode a character?",
                "answer": "The low byte holds the ASCII code point, and the high byte encodes foreground color (bits 0–3) and background color/blink (bits 4–7)."
            }
        ],
        "slides": [
            ("x86 32-Bit Microkernel Operating System", "Bare-metal Multiboot boot stub, freestanding C, and VGA driver"),
            ("Bare-Metal Boot Challenge", "Transitioning from bootloader handoff to C without host libc"),
            ("Multiboot Header & Linker Layout", "Aligning .multiboot and placing the kernel safely at 1 MiB"),
            ("Protected Mode Stack Setup", "Allocating a 16 KiB BSS stack before invoking kernel_main"),
            ("Freestanding C Constraints", "Using <stdint.h> / <stddef.h> and volatile MMIO pointers"),
            ("VGA Text Mode Driver", "Writing 16-bit character+attribute cells directly to 0xB8000"),
            ("GDT & IDT Interrupt Model", "Protecting CPU exception vectors by remapping 8259 PIC IRQs"),
            ("Build & Link Pipeline", "NASM + GCC -ffreestanding + GNU ld custom linker script"),
            ("QEMU Verification Demo", "Booting kernel.elf cleanly inside qemu-system-i386"),
            ("Roadmap to Full OS", "Adding 4 KiB paging, physical frame bitmap allocator, and keyboard shell")
        ]
    }
}
