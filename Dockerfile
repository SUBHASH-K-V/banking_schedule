# syntax=docker/dockerfile:1
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    BAOS_ENVIRONMENT=production \
    BAOS_LOG_LEVEL=INFO \
    BAOS_DATABASE_URL=sqlite:////var/lib/baos/baos.db \
    BAOS_CALENDAR_DIRECTORY=/var/lib/baos/calendars

WORKDIR /app

RUN groupadd --system baos && useradd --system --gid baos --create-home baos

COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN python -m pip install --no-cache-dir .

COPY data ./data
COPY scripts ./scripts
COPY docker-entrypoint.sh /usr/local/bin/baos-entrypoint
RUN chmod 755 /usr/local/bin/baos-entrypoint \
    && mkdir -p /var/lib/baos/calendars \
    && chown -R baos:baos /app /var/lib/baos

USER baos

EXPOSE 8000
VOLUME ["/var/lib/baos"]

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/health', timeout=3).read()" || exit 1

ENTRYPOINT ["/usr/local/bin/baos-entrypoint"]
CMD ["uvicorn", "baos.main:app", "--host", "0.0.0.0", "--port", "8000"]
