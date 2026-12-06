FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git less && rm -rf /var/lib/apt/lists/*
WORKDIR /app
# click at the recorded base commit. History is dropped so the agent cannot read upstream's future.
RUN git clone -q https://github.com/pallets/click.git /app && git checkout -q cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 && rm -rf .git \
 && pip install --no-cache-dir -e . pytest \
 && git init -q && git add -A && git -c user.name=base -c user.email=base@example.invalid commit -qm base
