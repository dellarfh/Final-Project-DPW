FROM apache/airflow:2.10.5-python3.11
USER root
RUN python -m venv /opt/pipeline-venv && chown -R airflow /opt/pipeline-venv
USER airflow
COPY requirements.txt /tmp/requirements.txt
RUN /opt/pipeline-venv/bin/pip install --no-cache-dir -r /tmp/requirements.txt