# docker run -it --rm \
#   -e POSTGRES_USER="postgres" \
#   -e POSTGRES_PASSWORD="postgres" \
#   -e POSTGRES_DB="ny_taxi" \
#   -v ny_taxi_postgres_data:/var/lib/postgresql \
#   -p 5432:5432 \
#   postgres:18
#   RUN pip install jupyterlab jedi ipykernel pandas sqlalchemy psycopg2-binary


FROM python:3.10-slim

WORKDIR /app

COPY notebook.py notebook.py

RUN pip install pandas sqlalchemy psycopg2-binary pyarrow tqdm

CMD ["python", "notebook.py"]