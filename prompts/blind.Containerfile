# Prover image for the blind studies (PREREGISTRATION.md, "Blind"): the provers and Python packages of the main image,
# without any of the project's code or data. Build it after the main image:
#   podman build -t eqprovers -f prompts/blind.Containerfile prompts
FROM localhost/soup:fn AS src

FROM docker.io/library/python:3.13.18-slim
RUN apt-get update && apt-get install -y --no-install-recommends libgmp10 libffi8 && rm -rf /var/lib/apt/lists/*
COPY --from=src /usr/local/bin/twee /usr/local/bin/vampire /usr/local/bin/prover9 /usr/local/bin/mace4 /usr/local/bin/eprover /usr/local/bin/
COPY --from=src /usr/local/lib/python3.13/site-packages /usr/local/lib/python3.13/site-packages
WORKDIR /work
CMD ["bash"]
