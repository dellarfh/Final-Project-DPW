import pytest

pytest.importorskip("airflow")
from airflow.models import DagBag  # noqa: E402


def test_dag_loads_with_expected_dependencies():
    bag = DagBag(dag_folder="dags", include_examples=False)
    assert bag.import_errors == {}
    dag = bag.dags["retail_segmentation_pipeline"]
    assert dag.task_ids == ["ingest", "validate", "build_star_schema", "analyze"]
    assert dag.get_task("validate").upstream_task_ids == {"ingest"}
    assert dag.get_task("build_star_schema").upstream_task_ids == {"validate"}
    assert dag.get_task("analyze").upstream_task_ids == {"build_star_schema"}