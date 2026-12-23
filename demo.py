"""Inspect the eye-count rule on a local video without opening a camera."""
import argparse
from pathlib import Path


def label(count):
    return "Awake" if count >= 2 else "Drowsy"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--check", action="store_true", help="test the rule only")
    source.add_argument("--video", type=Path, help="local video file")
    args = parser.parse_args()
    if args.check:
        for count, expected in enumerate(["Drowsy", "Drowsy", "Awake", "Awake"]):
            actual = label(count)
            if actual != expected:
                raise SystemExit(f"Expected {expected} for {count} eyes")
            print(f"{count} eyes -> {actual}")
        return

    if not args.video.is_file():
        parser.error("Supply an existing local video file.")
    import cv2

    def cascade(name):
        detector = cv2.CascadeClassifier(cv2.data.haarcascades + name + ".xml")
        if detector.empty():
            raise SystemExit(f"Missing cascade: {name}")
        return detector

    faces = cascade("haarcascade_frontalface_default")
    eyes = cascade("haarcascade_eye")
    video = cv2.VideoCapture(str(args.video.resolve()))
    try:
        ok, frame = video.read()
        if not ok:
            raise SystemExit("Cannot decode the first frame. Check the video format.")
        while ok:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            boxes = faces.detectMultiScale(gray, 1.3, 5)
            if not len(boxes):
                cv2.putText(frame, "No face", (10, 30), 0, 0.7, (0, 220, 255), 2)
            for x, y, w, h in boxes:
                count = len(eyes.detectMultiScale(gray[y:y+h, x:x+w]))
                status = label(count)
                color = (0, 220, 0) if status == "Awake" else (0, 0, 255)
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                cv2.putText(frame, f"{status} ({count} eyes)", (x, max(22, y-8)),
                            0, 0.65, color, 2)
            cv2.imshow("Eye detections | q to quit", frame)
            if cv2.waitKey(25) & 255 == ord("q"):
                break
            ok, frame = video.read()
    finally:
        video.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
