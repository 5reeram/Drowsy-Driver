# Drowsy Driver

How much can a camera tell us from a single frame? This prototype uses OpenCV to find a face, counts eye detections inside it and sends a one-character status to an Arduino Uno. A separate notebook explores whether a convolutional neural network can classify images as awake or drowsy.

The distinction matters. A blink, glare on glasses or a turn of the head can all make an eye disappear from the detector. The label describes what the camera picked up in that frame. **Use this for desktop experiments only. It has no validated role in driving or safety decisions.**

## Try the eye-count demo

[demo.py](demo.py) reproduces the per-face rule on a prerecorded clip. It needs no camera, model weights or Arduino. From the repository root in Windows PowerShell, run the built-in check with Python 3.

```powershell
python demo.py --check
```

The four examples use synthetic counts. Zero or one eye gives `Drowsy`, and two or three give `Awake`. This checks the decision boundary only.

The demo was checked with Python 3.12 and OpenCV 4.11 using a synthetic video with no faces. For playback, use a desktop Python installation and a local test clip you have permission to use. Replace the sample path below. No footage is bundled.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install opencv-python
.\.venv\Scripts\python.exe demo.py --video ".\clip.mp4"
```

Each box shows the label and eye count. Watch what happens when one eye drops out of view. The demo displays `No face` when it loses the face entirely. Press **Q** in the preview to quit.

## From frame to hardware

The original desktop prototype used a webcam. Only the host computer processed images. The board received a status over USB serial.

```mermaid
flowchart TD
    A[Camera frame] --> B[Grayscale image]
    B --> C[OpenCV frontal face cascade]
    C -->|Face found| D[Eye cascade inside face]
    D --> E{At least two eyes?}
    E -->|Yes| F[Awake · 0]
    E -->|No| G[Drowsy · 1]
    C -->|No face in original loop| F
    F --> H[USB serial · 9600 baud]
    G --> H
    H --> I[Arduino Uno]
    I --> J[LED and buzzer]
```

In [sss.py](sss.py), each frame starts as `Awake`. If several faces appear, the last face processed determines the serial message. There is no timer for sustained eye closure. The script loads a Keras model but never calls it to choose the status.

### Serial interface

The public script opens `COM5` and camera index `0`. It writes ASCII `1` for drowsy or `0` for awake, followed by a newline. The prototype sketch reads one byte per loop and ignores the newline. Its delays can leave it processing old frames.

| Prototype sketch | Behavior |
| --- | --- |
| D7 | LED output |
| D8 | Buzzer output |
| A0 | Independent analog input that can also trigger the outputs |
| Alert | Both outputs go high for two seconds and can repeat while the condition persists |

The [original Arduino illustration](ChatGPT%20Image%20Apr%2025%2C%202025%2C%2011_00_08%20AM.png) is a concept drawing. The sketch is absent from this repository. These pins describe the development sketch and differ from the earlier wiring notes. Check the firmware on the board before using any wiring illustration. The video demo never writes to a serial port.

The original hardware script also depends on NumPy, TensorFlow, OpenCV and pySerial. The script expects `drowsiness_detection_model better.h5`, while this repository lists `drowsiness_detection_model.h5`. As written, the script stops at model loading in a fresh clone. The loaded model is unused, so removing the load_model import and model assignment in a local copy clears that dependency. The serial port and compatible firmware are still required. Use the demo above to inspect the rule without those startup dependencies.

## CNN experiment

[Drowsy Working.ipynb](Drowsy%20Working.ipynb) trains on the Driver Drowsiness Dataset (DDD). To revisit training, install Jupyter, TensorFlow, NumPy, OpenCV and scikit-learn, then set `dataset_path` to a local directory containing `Drowsy/` and `Awake/`. The dataset is separate from the repository.

The notebook resizes color images to 64 × 64 and divides pixel values by 255. Two convolution and max-pooling stages use 32 and 64 filters. A 128-unit dense layer and dropout precede a two-class softmax. Class 0 means drowsy and class 1 means awake. **The serial alert uses the opposite numbering.**

The saved notebook run logged **1.0000 validation accuracy at epoch 20**. The notebook randomly split images 80/20 with seed 42 and used the 20% partition for validation during training. It did not group images by driver, so the same person could appear on both sides of the split. That score cannot establish performance on new drivers or measure the eye-count demo.

A stronger evaluation would hold out entire drivers and measure missed events and false alerts per hour on labeled video.
