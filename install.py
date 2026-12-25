"""Run from a trusted checkout. See docs/installation.md."""
import argparse
import hashlib
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time
import urllib.request

DEB_HASH = {
    "armhf":"d9a088a7c5eeef885b05c2df9f111f7087c76310f229e5999c7377ccd2ff571d",
    "arm64":"c740c5fe764a54ce66416fabc62a445088e08f4fb9e6275f73fdfc4648e800b6"}
TARGET = Path("/etc/viewpie/viewpie.yaml")
DEFAULT = Path("/usr/share/viewpie/viewpie.yaml")
SERVICE = "viewpie.service"
VERSION = "0.1.1-1"
LOG_RULE = Path("/etc/systemd/system/viewpie.service.d/20-private-logging.conf")
LOG_CONTENT = """[Service]
ExecStart=
ExecStart=/bin/bash -c 'exec /usr/bin/viewpie --config /etc/viewpie/viewpie.yaml 2> >(/usr/bin/sed -u -E "s|rtsps?://[^[:space:]]+|[redacted]|Ig" >&2)'
LogFilterPatterns=~[Rr][Tt][Ss][Pp][Ss]?://
"""

def protect_logs():
    """Keep full RTSP addresses out of the service journal on the pinned release."""
    require(not LOG_RULE.parent.is_symlink() and not LOG_RULE.is_symlink(),
            "Unexpected systemd override path.")
    LOG_RULE.parent.mkdir(mode=0o755, exist_ok=True)
    if LOG_RULE.exists():
        require(LOG_RULE.read_text()==LOG_CONTENT, "Review existing logging override.")
    else:
        with LOG_RULE.open("x") as out:
            out.write(LOG_CONTENT)
    run("systemctl","daemon-reload")
    require(str(LOG_RULE) in read("systemctl","show",SERVICE,"-p","DropInPaths","--value").split(),
            "Logging override was not loaded.")

def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)

def read(*cmd):
    return subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).strip()

def run(*cmd):
    subprocess.run(cmd, check=True)

def verify(data, expected):
    require(hashlib.sha256(data).hexdigest()==expected, "Checksum mismatch. Discard this download.")

def config(path):
    import stat
    flags=os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(path,flags),"rb") as f:
        st=os.fstat(f.fileno())
        require(stat.S_ISREG(st.st_mode) and st.st_mode & 0o077 == 0,
                "Use a regular private file with mode 0600.")
        require(st.st_uid in (0,int(os.environ.get("SUDO_UID",os.getuid()))),"Unexpected config owner.")
        data=f.read(131073)
    require(0 < len(data) <= 131072 and b".invalid" not in data and b"feeds:" in data
            and b"displays:" in data and b"rtsp" in data, "Provide a completed ViewPie configuration.")
    return data

def system_check():
    require(sys.platform=="linux" and Path("/run/systemd/system").is_dir(),
            "Run on the fresh Raspberry Pi OS Lite installation.")
    model=Path("/proc/device-tree/model").read_text().rstrip("\0")
    require("Raspberry Pi 3 Model B Plus" in model,"Expected a Raspberry Pi 3B+.")
    require(platform.freedesktop_os_release().get("VERSION_CODENAME")=="trixie",
            "Use Raspberry Pi OS Lite Trixie. This installer does not upgrade legacy OS images.")
    arch=read("dpkg","--print-architecture")
    require(arch in DEB_HASH,"Expected armhf or arm64.")
    require(not Path("/usr/bin/displaycameras").exists(),"Legacy viewer detected. Use a fresh card.")
    nodes=[Path("/dev")/p.parent.name for p in Path("/sys/class/video4linux").glob("video*/name")
           if "bcm2835-codec-decode" in p.read_text()]
    require(nodes and nodes[0].exists(),"Hardware decoder missing. Check stock Pi OS kernel and drivers.")
    require(any(Path("/dev/dri").glob("card*")),"Missing KMS device. Check full KMS.")
    print(model, arch, "decoder",nodes[0])
    return arch,nodes[0]

def fetch(arch,folder):
    name=f"viewpie_{VERSION}_{arch}.deb"
    dest=folder/name
    url="https://github.com/snoack/viewpie/releases/download/v0.1.1/"+name
    print("Downloading",name,flush=True)
    with urllib.request.urlopen(url,timeout=60) as response:
        require(response.geturl().startswith("https://"),"Unexpected release redirect.")
        data=response.read(32*1024*1024)
    verify(data,DEB_HASH[arch])
    dest.write_bytes(data)
    for field,value in (("Package","viewpie"),("Architecture",arch),("Version",VERSION)):
        require(read("dpkg-deb","-f",str(dest),field)==value,"Unexpected package metadata.")
    dest.chmod(0o644)
    folder.chmod(0o755)
    return str(dest)

def stage(data):
    import pwd
    account=pwd.getpwnam("viewpie")
    require(not TARGET.parent.is_symlink() and not TARGET.is_symlink(),"Unexpected configuration symlink.")
    with tempfile.TemporaryDirectory(dir="/etc") as tmp:
        path=Path(tmp)/"wall"
        path.write_bytes(data)
        path.chmod(0o600)
        os.chown(path,account.pw_uid,account.pw_gid)
        os.replace(path,TARGET)

def ready():
    return subprocess.run(["systemctl","is-active","--quiet",SERVICE]).returncode==0

def deploy(data):
    require(not TARGET.is_symlink() and not TARGET.parent.is_symlink(),"Unexpected config path.")
    old=TARGET.read_bytes()
    require(old==data or old==DEFAULT.read_bytes(),"Existing custom configuration retained. Review it manually.")
    was_active=ready()
    was_enabled=subprocess.run(["systemctl","is-enabled","--quiet",SERVICE]).returncode==0
    try:
        stage(data)
        run("systemctl","enable",SERVICE)
        run("systemctl","restart",SERVICE)
        pid=read("systemctl","show",SERVICE,"-p","MainPID","--value")
        time.sleep(12)
        require(ready() and pid.isdigit() and int(pid)>0 and
                pid==read("systemctl","show",SERVICE,"-p","MainPID","--value"),
                "ViewPie failed its startup check.")
        return pid
    except (Exception,KeyboardInterrupt):
        print("Restoring the previous configuration. Installed packages remain.")
        stage(old)
        run("systemctl","restart" if was_active else "stop",SERVICE)
        if not was_enabled: run("systemctl","disable",SERVICE)
        raise

def main():
    parser=argparse.ArgumentParser(description="Install ViewPie on a fresh Pi 3B+ Trixie Lite card")
    parser.add_argument("--config",type=Path,required=True)
    parser.add_argument("--dry-run",action="store_true",help="Local preflight only, no download or changes")
    args=parser.parse_args()
    os.environ["PATH"]="/usr/sbin:/usr/bin:/sbin:/bin"
    data=config(args.config)
    arch,decoder=system_check()
    if TARGET.exists():
        require(not TARGET.is_symlink() and not TARGET.parent.is_symlink() and
                (TARGET.read_bytes()==data or (DEFAULT.exists() and TARGET.read_bytes()==DEFAULT.read_bytes())),
                "Existing custom configuration retained. Use a fresh installation.")
    result=subprocess.run(["dpkg-query","-W","-f=${Status} ${Version}","viewpie"],
                          stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    installed=result.stdout.startswith("install ok installed ")
    require(not installed or result.stdout.strip()=="install ok installed "+VERSION,
            "Different ViewPie version installed. No automatic upgrade or downgrade.")
    print("Will", "reuse" if installed else "install", VERSION, "and enable ViewPie at boot. Network settings stay unchanged.")
    if args.dry_run:
        print("Local preflight passed. No changes or downloads.")
        return
    require(os.geteuid()==0,"Run sudo python3 -I install.py")
    if input("Install and start live playback now? [y/N] ").strip().lower()!="y":
        sys.exit("Cancelled.")
    if not installed:
        with tempfile.TemporaryDirectory(dir="/var/tmp") as tmp:
            deb=fetch(arch,Path(tmp))
            run("apt-get","update")
            run("apt-get","-s","--no-remove","install",deb)
            run("apt-get","-y","--no-remove","install",deb)
    protect_logs()
    pid=deploy(data)
    print("ViewPie active and enabled. Checking decoder handles.")
    try:
        count=sum(os.path.realpath(f)==str(decoder) for f in Path("/proc",pid,"fd").iterdir())
        print("Decoder handles seen:",count)
        if not count: print("Warning: hardware decode unconfirmed. Check HDMI, camera availability and decoder use.")
    except OSError:
        print("Decoder state unknown. Verify manually.")
    print("Check every tile and reboot when ready to test automatic startup.")

if __name__=="__main__":
    try: main()
    except (EOFError,KeyboardInterrupt):
        sys.exit("Cancelled. Check package state if installation had begun.")
    except (OSError,RuntimeError,subprocess.CalledProcessError) as exc:
        sys.exit("Stopped: "+str(exc))
