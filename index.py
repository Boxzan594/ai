import subprocess

cmdroot = ["su", "-c"]

def openroblox():
    cmd = cmdroot + ["am start -n com.roblox.client/.startup.LauncherAliasMain"]
    subprocess.run(cmd, check=True)

openroblox()