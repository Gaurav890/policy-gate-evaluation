FROM python:3.13.7-slim-bookworm@sha256:adafcc17694d715c905b4c7bebd96907a1fd5cf183395f0ebc4d3428bd22d92d AS base
COPY requirements-principal.txt /tmp/requirements-principal.txt
RUN python -m pip install --no-cache-dir -r /tmp/requirements-principal.txt
ENV PYTHONDONTWRITEBYTECODE=1
WORKDIR /artifact

FROM base AS manuscript
ARG TARGETARCH
RUN set -eu; \
    case "$TARGETARCH" in \
      amd64) pandoc_sha256=c224fab89f827d3623380ecb7c1078c163c769c849a14ac27e8d3bfbb914c9b4 ;; \
      arm64) pandoc_sha256=166a5a37387eb10bd4c4f242a8109beef755ac1e8d4eb039c6b5ebd1d918d8d7 ;; \
      *) printf 'Pandoc manuscript check supports amd64 and arm64; got %s\n' "$TARGETARCH" >&2; exit 1 ;; \
    esac; \
    python -c "import hashlib,pathlib,sys,urllib.request; p=pathlib.Path('/tmp/pandoc.tar.gz'); urllib.request.urlretrieve(sys.argv[1],p); actual=hashlib.sha256(p.read_bytes()).hexdigest(); sys.exit('Pandoc archive checksum mismatch') if actual != sys.argv[2] else None" \
      "https://github.com/jgm/pandoc/releases/download/3.8.3/pandoc-3.8.3-linux-$TARGETARCH.tar.gz" "$pandoc_sha256"; \
    tar -xzf /tmp/pandoc.tar.gz -C /tmp; \
    cp /tmp/pandoc-3.8.3/bin/pandoc /usr/local/bin/pandoc; \
    rm -rf /tmp/pandoc*; \
    pandoc --version

FROM base AS results
