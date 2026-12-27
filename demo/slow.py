"""ghossh to a private sshd on this machine over a slow link, for the tests."""
import atexit
import os
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time


def connect(port):
    """nc 127.0.0.1 port, which not every machine has."""
    s = socket.create_connection(("127.0.0.1", port))

    def up():
        while data := os.read(0, 65536):
            s.sendall(data)
        s.shutdown(socket.SHUT_WR)

    threading.Thread(target=up, daemon=True).start()
    while data := s.recv(65536):
        while data:
            data = data[os.write(1, data):]


if __name__ == "__main__":
    connect(int(sys.argv[1]))
    os._exit(0)

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
shutil.which("delay") or sys.exit("needs delay: https://github.com/rom1v/delay")
d = tempfile.mkdtemp()
atexit.register(shutil.rmtree, d, ignore_errors=True)
for key in ("host", "id"):
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", f"{d}/{key}"], check=True)
with socket.create_server(("127.0.0.1", 0)) as s:
    port = s.getsockname()[1]
with open(d + "/sshd", "w") as f:
    f.write(f"Port {port}\nListenAddress 127.0.0.1\nPidFile none\nHostKey {d}/host\n"
            f"AuthorizedKeysFile {d}/id.pub\nStrictModes no\nUsePAM no\n")
sshd = subprocess.Popen(["/usr/sbin/sshd", "-D", "-f", d + "/sshd", "-E", d + "/log"])
atexit.register(sshd.terminate)
for _ in range(50):
    try:
        socket.create_connection(("127.0.0.1", port)).close()
        break
    except OSError:
        time.sleep(0.1)
else:
    sys.exit("sshd didn't start: " + open(d + "/log").read())


def ghossh(ms, command):
    """Becomes ghossh, with a round trip of ms."""
    slow = f"delay -b 16m {ms // 2}"
    nc = shlex.join([sys.executable, os.path.abspath(__file__), str(port)])
    options = [f"ProxyCommand={slow} | {nc} | {slow}", f"IdentityFile={d}/id", "IdentitiesOnly=yes",
               "StrictHostKeyChecking=no", "UserKnownHostsFile=/dev/null", "LogLevel=ERROR"]
    args = [x for o in options for x in ("-o", o)]
    os.execv(root + "/bin/ghossh", ["ghossh", "-F", "none", *args, "slow", command])
