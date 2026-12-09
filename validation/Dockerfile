FROM python:3.13.7-slim-bookworm@sha256:adafcc17694d715c905b4c7bebd96907a1fd5cf183395f0ebc4d3428bd22d92d
COPY requirements-native-replay.txt /tmp/requirements-native-replay.txt
RUN python -m pip install --no-cache-dir -r /tmp/requirements-native-replay.txt && python -m pip check
ENV PYTHONDONTWRITEBYTECODE=1 PYTHON_DOTENV_DISABLED=1 PYTHONNOUSERSITE=1
WORKDIR /artifact
ENTRYPOINT ["python", "-B", "validation/run.py"]
