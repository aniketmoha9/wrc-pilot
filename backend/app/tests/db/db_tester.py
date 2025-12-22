import pandas as pd
from sqlmodel import Session, create_engine
from sqlalchemy import text   
from app.core.config import settings
from app.tests.db.test_queries import SQL_QUERIES



class DatabaseTester:
    """Utility class for testing database queries and operations"""

    def __init__(self):
        connect_args={
            'protocol': 'https',
        }
        self.engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI), connect_args=connect_args)

    def execute_query(self, query: str, params: dict | None = None) -> pd.DataFrame:
        """Execute a SQL query with optional parameters and return results as DataFrame"""
        params = params or {}
        with Session(self.engine) as session:
            result = session.execute(text(query), params)
            rows = result.mappings().all()
            df = pd.DataFrame(rows)
        return df

    def run_all_test_queries(self):
        """Run all predefined test queries"""
        total = len(SQL_QUERIES)
        print(f"\nRunning {total} DB test queries...\n")
        passed = 0

        for i, q in enumerate(SQL_QUERIES, start=1):
            name = q.get("name", f"Query #{i}")
            sql = q["sql"]
            params = q.get("params") or {}

            print(f"\n{'='*80}")
            print(f"({i}/{total}) {name}")
            print("-"*80)
            try:
                df = self.execute_query(sql, params)
                print(df if not df.empty else "[no rows]")
                passed += 1
            except Exception as e:
                print(f"Error executing '{name}': {e}")

        print(f"\nCompleted. {passed}/{total} queries executed successfully.\n")



if __name__ == "__main__":
    db_tester = DatabaseTester()
    db_tester.run_all_test_queries()
