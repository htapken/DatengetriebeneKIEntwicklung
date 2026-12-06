FROM ghcr.io/quarto-dev/quarto:latest
RUN apt-get update && apt-get install -y --no-install-recommends python3-pip python3-venv openjdk-21-jdk-headless postgresql-client \
 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /tmp/requirements.txt
RUN pip install --break-system-packages -r /tmp/requirements.txt
