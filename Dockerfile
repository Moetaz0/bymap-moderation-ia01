FROM python:3.12-slim
WORKDIR /srv
RUN pip install --no-cache-dir fastapi==0.168.5 uvicorn==0.58.0 pandas==3.0.6 scikit-learn==1.9.1 joblib==1.6.0 imagehash==5.0.3 pillow==13.0.0.post1 python-multipart==0.0.37
COPY app/ app/
COPY data/images/originals/ data/images/originals/
COPY eval/ eval/
COPY data/splits/ data/splits/
# Train inside the image so the model matches the installed library versions
RUN python eval/train_baseline.py
RUN useradd --no-create-home api
USER api
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
