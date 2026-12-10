import subprocess

cmdroot = ["su", "-c"]

def openroblox():
    cmd = cmdroot + ["monkey -p com.roblox.client -c android.intent.category.LAUNCHER 1"]
    subprocess.run(cmd, check=True)

openroblox()