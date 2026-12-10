import subprocess

cmdroot = ["su", "-c"]

def openroblox():
    cmd = cmdroot + ["am start -n com.roblox.client/.startup.LauncherAliasMain"]
    subprocess.run(cmd, check=True)


def is_roblox_running():
    return subprocess.run(cmdroot + ["pidof com.roblox.client"], capture_output=True).returncode == 0

if __name__ == "__main__":
    running = is_roblox_running()
    print("Is Running:", running)
    if not running:
        openroblox()