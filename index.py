import subprocess

cmdroot = ["su", "-c"]

def openroblox():
    cmd = cmdroot + ["am start -n com.roblox.client/.startup.LauncherAliasMain"]
    subprocess.run(cmd, check=True)

def is_roblox_open():
    out = subprocess.run(cmdroot + ["dumpsys window | grep mCurrentFocus"], capture_output=True, text=True).stdout
    return "com.roblox.client" in out

if __name__ == "__main__":
    print("Is Open:", is_roblox_open())