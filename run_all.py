"""Run the whole pipeline: generate -> clean -> checks -> SQL export -> insights.

    python run_all.py
"""
from src import (budget_check, clean_data, export_oracle_sql, generate_data,
                 generate_insights, reconcile, run_sqlite)


def run():
    generate_data.main()
    clean_data.main()
    reconcile.main()
    budget_check.main()
    export_oracle_sql.main()
    run_sqlite.main()
    generate_insights.main()


if __name__ == "__main__":
    run()
