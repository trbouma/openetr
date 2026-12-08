FROM python:3.11-slim-bookworm AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PATH=/opt/venv/bin:$PATH

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential git ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && python -m venv /opt/venv

WORKDIR /build

COPY pyproject.toml README.md /build/
COPY openetr /build/openetr
COPY app/requirements.txt /build/app/requirements.txt

RUN pip install . \
    && pip install -r app/requirements.txt

# Match the native revision and pure-signature profiles used by Spurline.
FROM builder AS pq-builder
RUN apt-get update \
    && apt-get install -y --no-install-recommends cmake ninja-build libssl-dev coreutils \
    && rm -rf /var/lib/apt/lists/*
ARG LIBOQS_REF=5a1a854b0dc9f2141bdc771c555ee60c37950183
RUN git init /tmp/liboqs \
    && git -C /tmp/liboqs remote add origin https://github.com/open-quantum-safe/liboqs.git \
    && GIT_TERMINAL_PROMPT=0 timeout --kill-after=30s 600s \
       git -C /tmp/liboqs -c http.lowSpeedLimit=1024 -c http.lowSpeedTime=60 \
       fetch --depth=1 --no-tags origin "${LIBOQS_REF}" \
    && git -C /tmp/liboqs checkout --detach FETCH_HEAD \
    && test "$(git -C /tmp/liboqs rev-parse HEAD)" = "${LIBOQS_REF}"
RUN cmake -S /tmp/liboqs -B /tmp/liboqs/build -G Ninja \
       -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON -DOQS_BUILD_ONLY_LIB=ON \
       -DOQS_USE_OPENSSL=ON '-DOQS_MINIMAL_BUILD=SIG_ml_dsa_44;SIG_ml_dsa_65;SIG_ml_dsa_87;KEM_ml_kem_768;SIG_slh_dsa_pure_sha2_128s;SIG_slh_dsa_pure_sha2_128f;SIG_slh_dsa_pure_sha2_192s;SIG_slh_dsa_pure_sha2_192f;SIG_slh_dsa_pure_sha2_256s;SIG_slh_dsa_pure_sha2_256f;SIG_slh_dsa_pure_shake_128s;SIG_slh_dsa_pure_shake_128f;SIG_slh_dsa_pure_shake_192s;SIG_slh_dsa_pure_shake_192f;SIG_slh_dsa_pure_shake_256s;SIG_slh_dsa_pure_shake_256f' \
       -DCMAKE_INSTALL_PREFIX=/opt/liboqs \
    && cmake --build /tmp/liboqs/build --parallel 4 \
    && cmake --install /tmp/liboqs/build

FROM python:3.11-slim-bookworm AS runtime

ARG OPENETR_GIT_COMMIT=unknown

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH=/opt/venv/bin:$PATH \
    OPENETR_GIT_COMMIT=${OPENETR_GIT_COMMIT} \
    OPENETR_LIBOQS_PATH=/opt/liboqs/lib/liboqs.so

RUN apt-get update \
    && apt-get install -y --no-install-recommends libssl3 ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 10001 openetr \
    && useradd --uid 10001 --gid 10001 --create-home openetr \
    && mkdir -p /home/openetr/.openetr \
    && chown openetr:openetr /home/openetr/.openetr

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
COPY --from=pq-builder /opt/liboqs /opt/liboqs
COPY app /app/app
COPY assets /app/assets

USER openetr

RUN python -c "from stroma.pq import PQBackend; from stroma.event_algorithms import ALGORITHMS; [PQBackend('/opt/liboqs/lib/liboqs.so', algorithm=a) for a in ALGORITHMS if a != 'schnorr']"

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import json, urllib.request; response = json.load(urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)); assert response.get('status') == 'ok'"

CMD ["gunicorn", "app.main:app", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000", "--worker-tmp-dir", "/tmp", "--no-control-socket"]
