FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN useradd -m app && chown -R app:app /app
USER app
CMD ["python", "agent.py", "demo"]
