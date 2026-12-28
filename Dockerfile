FROM apache/airflow:3.1.3-python3.12

WORKDIR /opt/airflow

COPY --chown=airflow:root requirements.txt /tmp/requirements.txt

RUN python -m venv /home/airflow/project_venv

RUN /home/airflow/project_venv/bin/pip install --no-cache-dir \
    -r /tmp/requirements.txt

COPY --chown=airflow:root src/ /opt/airflow/src/
COPY --chown=airflow:root dags/ /opt/airflow/dags/
COPY --chown=airflow:root dbt/ /opt/airflow/dbt/
COPY --chown=airflow:root tests/ /opt/airflow/tests/

# Use the safe dbt profile template
COPY --chown=airflow:root dbt/profiles.example.yml /opt/airflow/dbt/profiles.yml