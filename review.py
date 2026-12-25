"""Run a committed Git snapshot inside a disposable Docker container. Python 3.10+."""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import re
import secrets
import subprocess as sp
import sys
import tempfile
import threading
import json
from engine.safety import safe_output

IMAGE = "mergeproof-python:3"
LIMIT = 64 * 1024
SOURCE_LIMIT = 64 * 1024 * 1024
WORK = "/tmp/project"


# Some Docker Desktop versions list short tags but only resolve canonical names.
BUILTIN_TAGS = {IMAGE, "mergeproof-py:3", "mergeproof-node:4", "mergeflight-browser:3"}


def docker_cmd(context,*args):
    if len(args) >= 3 and args[:2] == ("image", "inspect") and args[2] in BUILTIN_TAGS:
        args = (*args[:2], "docker.io/library/" + args[2], *args[3:])
    return ["docker",*(["--context",context] if context else []),*args]


def git(repo, *args):
    result = sp.run(["git", "-C", str(repo), *args], capture_output=True, timeout=25)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors="replace").strip()[:600])
    return result.stdout.decode().strip()


def resolve(repo, ref):
    return git(repo, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}")


def bounded(args, seconds, source=None, check=True, on_output=None):
    """Drain output continuously, retaining only the last 64 KiB in host memory."""
    proc = sp.Popen(args, stdin=source or sp.DEVNULL, stdout=sp.PIPE, stderr=sp.STDOUT)
    data = bytearray()
    def drain():
        with proc.stdout:
            for part in iter(lambda: proc.stdout.read1(4096), b""):
                data.extend(part)
                del data[:-LIMIT]
                if on_output and b"\n" in part:
                    complete=bytes(data).rsplit(b"\n",1)[0]
                    on_output(safe_output(complete.decode("utf-8",errors="replace"))[-6000:])
    reader = threading.Thread(target=drain, daemon=True)
    reader.start()
    try:
        status = proc.wait(timeout=seconds)
    except BaseException:
        proc.kill()
        proc.wait()
        raise
    finally:
        reader.join(timeout=3)
    msg = data.decode("utf-8", errors="replace").strip()
    if on_output:on_output(safe_output(msg)[-6000:])
    if status and check:
        raise RuntimeError(safe_output(msg)[-1000:] or f"{args[0]} exited {status}")
    return status, msg


def archive(repo, sha, dst):
    """Only the committed tree crosses into the container. Never unpack it on the host."""
    process = sp.Popen(["git", "-C", str(repo), "archive", "--format=tar", sha],
                       stdout=sp.PIPE, stdin=sp.DEVNULL)
    try:
        with process.stdout:
            for part in iter(lambda: process.stdout.read(65536), b""):
                if dst.tell() + len(part) > SOURCE_LIMIT:
                    raise RuntimeError("Archive exceeds 64 MiB. Use a smaller project.")
                dst.write(part)
        if process.wait(timeout=30):
            raise RuntimeError("git archive failed")
        dst.seek(0)
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()


class Sandbox:
    def __init__(self, repo, ref, ttl=300, image=IMAGE, large=False,context=None):
        self.repo = Path(repo)
        self.sha = resolve(repo, ref)
        self.name = "mergeproof-" + secrets.token_hex(8)
        if not 5 <= ttl <= 1800:
            raise ValueError("TTL must be between 5 and 1800 seconds")
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._/@:-]*", image):
            raise ValueError("Invalid image reference")
        self.ttl, self.image = ttl, image
        self.large = large
        self.context=context
        self.started = False
        self.security = {}

    def __enter__(self):
        with tempfile.TemporaryFile() as src:
            archive(self.repo, self.sha, src)
            try:
                self.started = True
                bounded(docker_cmd(self.context,"run", "--detach", "--rm", "--pull=never",
                         "--name", self.name, "--label", "app=mergeproof",
                         "--label", "prlab.sha=" + self.sha,
                         "--network=none", "--read-only", "--user=65534:65534", "--no-healthcheck", "--init",
                         "--cap-drop=ALL", "--security-opt=no-new-privileges",
                         *(["--memory=1536m", "--memory-swap=1536m", "--cpus=2", "--pids-limit=256"]
                           if self.large else ["--memory=256m", "--memory-swap=256m","--cpus=1","--pids-limit=64"]),
                         "--ulimit", "nofile=512:512",
                         "--tmpfs", "/tmp:rw,nosuid,nodev,size="+("512m" if self.large else "128m")+",mode=1777",
                         "--env", "HOME=/tmp", "--env", "PYTHONDONTWRITEBYTECODE=1",
                         "--log-driver=none", "--entrypoint", "sleep",
                         self.image, str(self.ttl)), 25)
                inspection=sp.run(docker_cmd(self.context,"inspect",self.name),capture_output=True,timeout=12,check=True)
                config=json.loads(inspection.stdout)[0]
                host=config["HostConfig"]
                self.security={
                    "network_off":host.get("NetworkMode")=="none",
                    "root_readonly":host.get("ReadonlyRootfs") is True,
                    "non_root":config["Config"].get("User")=="65534:65534",
                    "no_capabilities":"ALL" in (host.get("CapDrop") or []),
                    "no_privilege_escalation":any("no-new-privileges" in v for v in (host.get("SecurityOpt") or [])),
                    "no_host_mounts":not host.get("Binds") and not any(m.get("Type") in ("bind","volume") for m in config.get("Mounts",[])),
                    "limited_resources":host.get("Memory",0)>0 and host.get("PidsLimit",0)>0 and host.get("NanoCpus",0)>0,
                    "no_privileged_mode":not host.get("Privileged"),
                }
                if not all(self.security.values()):
                    raise RuntimeError("Container isolation validation failed.")
                bounded(docker_cmd(self.context,"exec", "-i", self.name, "/bin/sh", "-ec",
                         "mkdir /tmp/project && cd /tmp/project && tar -xf -"), 25, src)
            except BaseException:
                self.close()
                raise
        return self

    def command(self, args, flags=()):
        return docker_cmd(self.context,"exec", *flags, "-w", WORK, self.name, *args)

    def run(self, *args, seconds=20, check=True, detached=False, on_output=None):
        return bounded(self.command(args, ["-d"] if detached else []), seconds, check=check,on_output=on_output)

    def close(self):
        if self.started:
            status, msg = bounded(docker_cmd(self.context,"rm", "-fv", self.name), 15, check=False)
            if status and "no such container" not in msg.lower():
                raise RuntimeError("Cleanup failed for " + self.name + " " + msg)
            self.started = False

    def __exit__(self, *_):
        self.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["check", "shell"])
    p.add_argument("--repo", default=".")
    choice = p.add_mutually_exclusive_group()
    choice.add_argument("--ref", help="Already fetched Git commit or ref. Default HEAD")
    choice.add_argument("--pr", type=int, help="Local refs/pull/NUMBER/merge")
    p.add_argument("--image", default=IMAGE, help="Trusted, locally available Linux test image")
    p.add_argument("--ttl", default=300, type=int)
    args = sys.argv[1:]
    sep = args.index("--") if "--" in args else len(args)
    options, command = p.parse_args(args[:sep]), args[sep+1:]
    if options.pr is not None and options.pr <= 0:
        p.error("PR number must be positive")
    ref = f"refs/pull/{options.pr}/merge" if options.pr else options.ref or "HEAD"
    box = Sandbox(options.repo, ref, options.ttl, options.image)
    print(f"Testing {box.sha} in {box.name} for up to {box.ttl}s", flush=True)
    with box:
        if options.mode == "shell":
            status = sp.call(box.command(command or ["/bin/sh"], ["-it"]))
        else:
            status, logs = box.run(*(command or ["python", "-m", "unittest", "discover", "-v"]),
                                   seconds=box.ttl, check=False)
            # Prevent test output from being interpreted as GitHub Actions commands.
            if os.getenv("GITHUB_ACTIONS") == "true":
                token = secrets.token_hex(24)
                print("::stop-commands::" + token)
                print(logs)
                print("::" + token + "::")
            else:
                print(logs)
    print("Removed " + box.name)
    return status


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, OSError, ValueError, sp.TimeoutExpired) as error:
        print("Sandbox error -", error, file=sys.stderr)
        sys.exit(2)
