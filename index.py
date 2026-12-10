import subprocess
import time
from pathlib import Path

import cv2
import numpy as np

ROOT_CMD = ["su", "-c"]
IMAGE_FOLDER = "imagefolder"
THRESHOLD = 0.75  # ปรับลงได้ถ้าหาปุ่มไม่เจอ แต่ต่ำกว่า 0.65 เสี่ยงกดพลาด


def run_shell(command, timeout=5):
    return subprocess.run(ROOT_CMD + [command], check=True, timeout=timeout)


def open_roblox():
    run_shell("am start -n com.roblox.client/.startup.LauncherAliasMain")


def is_roblox_open():
    result = subprocess.run(
        ROOT_CMD + ["dumpsys window | grep mCurrentFocus"],
        capture_output=True,
        text=True,
        timeout=5,
    )
    return "com.roblox.client" in result.stdout


def load_templates(folder):
    templates = {}
    for file in sorted(Path(folder).iterdir()):
        if file.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
            continue
        image = cv2.imread(str(file), cv2.IMREAD_GRAYSCALE)
        if image is not None:
            templates[file.stem] = image
    assert templates, f"ไม่พบไฟล์ภาพใน {folder}"
    return templates


def capture_screen():
    # shortcut: ยังใช้ PNG ผ่าน stdout, ถ้าเกมหนักจนช้าเกิน 2 วิค่อยเปลี่ยนเป็น screencap แบบ raw
    result = subprocess.run(
        ROOT_CMD + ["screencap -p"],
        capture_output=True,
        check=True,
        timeout=15,
    )
    if not result.stdout:
        return None
    buffer = np.frombuffer(result.stdout, dtype=np.uint8)
    return cv2.imdecode(buffer, cv2.IMREAD_GRAYSCALE)


def find_button(screen, template):
    # ข้ามรูปที่ใหญ่กว่าหน้าจอ เพื่อไม่ให้ matchTemplate โยน error
    if template.shape[0] > screen.shape[0] or template.shape[1] > screen.shape[1]:
        return None
    result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
    _, score, _, (x, y) = cv2.minMaxLoc(result)
    if score < THRESHOLD:
        return None
    height, width = template.shape
    return x + width // 2, y + height // 2, score


def run_one_round(templates):
    if not is_roblox_open():
        open_roblox()
        time.sleep(5)
        return

    screen = capture_screen()
    if screen is None:
        return

    for name, template in templates.items():
        match = find_button(screen, template)
        if match is not None:
            x, y, score = match
            run_shell(f"input tap {x} {y}")
            print(f"tapped {name}: ({x}, {y}) score={score:.2f}", flush=True)
            time.sleep(1)
            return


if __name__ == "__main__":
    templates = load_templates(IMAGE_FOLDER)
    sample = next(iter(templates.values()))
    check = find_button(sample, sample)
    assert check is not None and check[:2] == (sample.shape[1] // 2, sample.shape[0] // 2)
    print("loaded:", list(templates.keys()), flush=True)

    while True:
        try:
            run_one_round(templates)
        except KeyboardInterrupt:
            break
        except Exception as err:
            print(f"[err] {type(err).__name__}: {err}", flush=True)
            time.sleep(5)
            continue
        time.sleep(1)