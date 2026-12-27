"""ghossh to this machine over a slow link, for the tests. There is no server to
start: ssh talks to an sshd of its own, through a delay each way."""
import atexit
import os
import shutil
import subprocess
import sys
import tempfile

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
shutil.which("delay") or sys.exit("needs delay: https://github.com/rom1v/delay")
d = tempfile.mkdtemp()
atexit.register(shutil.rmtree, d, ignore_errors=True)
for key in ("host", "id"):
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", f"{d}/{key}"], check=True)
with open(d + "/sshd", "w") as f:
    f.write(f"HostKey {d}/host\nAuthorizedKeysFile {d}/id.pub\nStrictModes no\nUsePAM no\n")


def ghossh(ms, command):
    """Becomes ghossh, with a round trip of ms."""
    slow = f"delay -b 16m {ms // 2}"
    proxy = f"{slow} | /usr/sbin/sshd -i -f {d}/sshd -E {d}/log | {slow}"
    options = [f"ProxyCommand={proxy}", f"IdentityFile={d}/id", "IdentitiesOnly=yes",
               "StrictHostKeyChecking=no", "UserKnownHostsFile=/dev/null", "LogLevel=ERROR"]
    args = [x for o in options for x in ("-o", o)]
    os.execv(root + "/bin/ghossh", ["ghossh", "-F", "none", *args, "slow", command])
