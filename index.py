import subprocess, time, cv2
from pathlib import Path

cmdroot = ["su", "-c"]
imagefolder = "imagefolder"
SCREEN = "/sdcard/screen.png"
THRESHOLD = 0.85

def run(sh, timeout=5):
    return subprocess.run(cmdroot + [sh], check=True, timeout=timeout)

def openroblox():
    run("am start -n com.roblox.client/.startup.LauncherAliasMain")

def is_roblox_open():
    out = subprocess.run(cmdroot + ["dumpsys window | grep mCurrentFocus"], capture_output=True, text=True, timeout=5).stdout
    return "com.roblox.client" in out

def load_templates(folder):
    # เรียงตามชื่อไฟล์ เพื่อให้จัดลำดับปุ่มที่อยากให้เช็กก่อน-หลังได้
    tpls = {}
    for p in sorted(Path(folder).iterdir()):
        if p.suffix.lower() in {".png", ".jpg", ".jpeg"}:
            img = cv2.imread(str(p), 0)
            if img is not None:
                tpls[p.stem] = img
    assert tpls, f"ไม่พบไฟล์ภาพใน {folder}"
    return tpls

def find_btn(screen, tpl):
    res = cv2.matchTemplate(screen, tpl, cv2.TM_CCOEFF_NORMED)
    _, score, _, (x, y) = cv2.minMaxLoc(res)
    if score < THRESHOLD:
        return None
    h, w = tpl.shape[:2]
    return x + w // 2, y + h // 2

if __name__ == "__main__":
    templates = load_templates(imagefolder)
    first = next(iter(templates.values()))
    assert find_btn(first, first) == (first.shape[1] // 2, first.shape[0] // 2)
    print("loaded:", list(templates.keys()), flush=True)

    while True:
        try:
            if not is_roblox_open():
                openroblox()
                time.sleep(5)
                continue
            run(f"screencap -p {SCREEN}")
            screen = cv2.imread(SCREEN, 0)
            if screen is not None:
                # shortcut: กดปุ่มแรกที่เจอแล้วเริ่มแคปจอใหม่, ถ้าต้องกดหลายปุ่มในเฟรมเดียวให้เอา break ออก
                for name, tpl in templates.items():
                    pos = find_btn(screen, tpl)
                    if pos:
                        run(f"input tap {pos[0]} {pos[1]}")
                        print(f"tapped {name}: {pos}", flush=True)
                        time.sleep(1)  # พักเพิ่ม 1 วิ (รวมเป็น 2 วิ) รอหน้าจอเปลี่ยน
                        break
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"[err] {type(e).__name__}: {e}", flush=True)
            time.sleep(5)
            continue
        time.sleep(1)