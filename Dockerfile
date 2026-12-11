FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY prawdowid prawdowid
COPY web web
COPY dane dane
ENV PRAWDOWID_DZIENNIK=/tmp/dziennik.db
EXPOSE 8012
USER nobody
CMD ["python", "-m", "uvicorn", "prawdowid.api:app", "--host", "0.0.0.0", "--port", "8012"]
