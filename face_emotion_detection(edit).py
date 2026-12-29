
import cv2
from deepface import DeepFace


def find_camera():
    backends = (
        ("Media Foundation", cv2.CAP_MSMF),
        ("DirectShow", cv2.CAP_DSHOW),
    )

    for name, backend in backends:
        for index in range(4):
            camera = cv2.VideoCapture(index, backend)
            if camera.isOpened():
                ret, frame = camera.read()
                if ret and frame is not None:
                    print(f"Camera found: index {index}, {name}")
                    return camera
            camera.release()

    return None


def main():
    camera = find_camera()
    if camera is None:
        print("Error: no usable webcam was found.")
        print("Close apps using the camera, check Windows Settings > Privacy > Camera,")
        print("and make sure the Integrated Camera is enabled in Device Manager.")
        return 1

    print("Face and Emotion Detection Started")
    print("Press Q to exit")

    frame_count = 0
    results = []
    analysis_error = None

    try:
        while True:
            ret, frame = camera.read()
            if not ret:
                print("Cannot read from the webcam.")
                break

            frame_count += 1
            if frame_count % 10 == 0:
                try:
                    results = DeepFace.analyze(
                        img_path=frame,
                        actions=["emotion"],
                        detector_backend="opencv",
                        enforce_detection=False,
                        silent=True,
                    )
                    if isinstance(results, dict):
                        results = [results]
                    analysis_error = None
                except Exception as exc:
                    results = []
                    if str(exc) != analysis_error:
                        print(f"Emotion analysis paused: {exc}")
                        analysis_error = str(exc)

            for face in results:
                region = face.get("region", {})
                x = region.get("x", 0)
                y = region.get("y", 0)
                w = region.get("w", 0)
                h = region.get("h", 0)

                if w > 0 and h > 0:
                    emotion = face.get("dominant_emotion", "Unknown")
                    confidence = face.get("emotion", {}).get(emotion, 0)

                    cv2.rectangle(
                        frame,
                        (x, y),
                        (x + w, y + h),
                        (0, 255, 0),
                        2,
                    )
                    cv2.putText(
                        frame,
                        f"{emotion}: {confidence:.1f}%",
                        (x, max(y - 10, 20)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 0),
                        2,
                    )

            cv2.imshow("Face and Emotion Detection", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    except KeyboardInterrupt:
        print("\nStopped by user.")
    finally:
        camera.release()
        cv2.destroyAllWindows()

    print("Detection Stopped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
