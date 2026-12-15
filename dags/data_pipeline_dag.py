"""DAG Airflow: ingest -> validate -> model -> analyze."""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.models.param import Param
from airflow.operators.bash import BashOperator

# Dependensi pipeline dipasang di venv terpisah agar tidak bentrok dengan Airflow
RUN = "cd /opt/project && /opt/pipeline-venv/bin/python -m src.cli"

with DAG(
    dag_id="retail_segmentation_pipeline",
    start_date=datetime(2026, 12, 1),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(seconds=30)},
    params={
        "until": Param("", type=["null", "string"], pattern=r"^$|^\d{4}-\d{2}$",
                       description="Muat sampai bulan YYYY-MM, kosong = semua"),
        "reset": Param(False, type="boolean", description="Mulai dari awal"),
        "min_valid_ratio": Param(0.5, type="number", minimum=0, maximum=1,
                                 description="Isi 0.99 untuk demo kegagalan"),
    },
    tags=["proyek-akhir"],
) as dag:
    ingest = BashOperator(
        task_id="ingest",
        bash_command=RUN + " ingest --until '{{ params.until or '' }}'"
                           "{% if params.reset %} --reset{% endif %}",
    )
    validate = BashOperator(
        task_id="validate",
        bash_command=RUN + " validate --min-valid-ratio {{ params.min_valid_ratio }}",
    )
    model = BashOperator(task_id="build_star_schema", bash_command=RUN + " model")
    analyze = BashOperator(task_id="analyze", bash_command=RUN + " analyze")

    ingest >> validate >> model >> analyze