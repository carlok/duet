# SSH/SCP client for the pair census's GPU pod (rule 1: nothing on the host). The same pinned base as Containerfile.
#   podman build -t soup-ssh -f soup/pairs_gpu/ssh.Containerfile soup/pairs_gpu
FROM docker.io/library/python:3.13.18-slim
RUN apt-get update && apt-get install -y --no-install-recommends openssh-client=1:10.0p1-7+deb13u4 \
    && rm -rf /var/lib/apt/lists/*
