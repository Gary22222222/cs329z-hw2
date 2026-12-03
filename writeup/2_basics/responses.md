# Section 2: Basics

## 2.2.1 Docker ensures reproducibility

**Problem 1 (`docker-setup`)**

1. Paste the commands you used to pull `ubuntu:22.04` and start an interactive container, followed by the output from inside the container that confirms its operating system (e.g., `cat /etc/os-release`).

   ```text
   PS> docker pull ubuntu:22.04
   Status: Downloaded newer image for ubuntu:22.04
   docker.io/library/ubuntu:22.04

   PS> docker run --rm -it ubuntu:22.04 bash
   root@8da7e53e0379:/# cat /etc/os-release
   PRETTY_NAME="Ubuntu 22.04.5 LTS"
   NAME="Ubuntu"
   VERSION_ID="22.04"
   VERSION="22.04.5 LTS (Jammy Jellyfish)"
   VERSION_CODENAME=jammy
   ID=ubuntu
   root@8da7e53e0379:/# exit
   ```

## 2.2.2 Harbor defines evaluation primitives

**Problem 2 (`harbor-setup`)**

1. Paste the output of `uv run harbor --version` and `docker version`.

   ```text
   PS> uv run --locked harbor --version
   0.18.0

   PS> docker version
   Client:
    Version:           28.3.2
    API version:       1.51
    Go version:        go1.24.5
    Git commit:        578ccf6
    Built:             Wed Jul  9 16:12:31 2025
    OS/Arch:           windows/amd64
    Context:           desktop-linux

   Server: Docker Desktop 4.43.2 (199162)
    Engine:
     Version:          28.3.2
     API version:      1.51 (minimum version 1.24)
     Go version:       go1.24.5
     Git commit:       e77ff99
     Built:            Wed Jul  9 16:13:55 2025
     OS/Arch:          linux/amd64
     Experimental:     false
    containerd:
     Version:          1.7.27
     GitCommit:        05044ec0a9a75232cad458027ca83437aae3f4da
    runc:
     Version:          1.2.5
     GitCommit:        v1.2.5-0-g59923ef
    docker-init:
     Version:          0.19.0
     GitCommit:        de40ad0
   ```

2. From `uv run harbor --help`, which commands start an evaluation job and browse completed results?

   `uv run harbor run` starts an evaluation job. It is an alias for
   `uv run harbor job start`. `uv run harbor view <jobs-dir>` starts a local
   web server for browsing saved trajectories and completed results.
