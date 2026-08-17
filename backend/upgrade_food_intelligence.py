from sqlalchemy import text

from app.database import engine


NEW_COLUMNS = {
    "food_role": (
        "ALTER TABLE foods "
        "ADD COLUMN food_role VARCHAR "
        "DEFAULT 'other'"
    ),

    "meal_types": (
        "ALTER TABLE foods "
        "ADD COLUMN meal_types VARCHAR "
        "DEFAULT ''"
    ),
}


def upgrade_database():

    print("=" * 60)
    print("FOOD INTELLIGENCE SCHEMA UPGRADE")
    print("=" * 60)

    with engine.connect() as connection:

        existing_columns = connection.execute(
            text("PRAGMA table_info(foods)")
        ).fetchall()

        existing_names = {
            row[1]
            for row in existing_columns
        }

        added = 0
        skipped = 0

        for column_name, sql in NEW_COLUMNS.items():

            if column_name in existing_names:

                print(
                    f"SKIPPED: {column_name} already exists"
                )

                skipped += 1
                continue

            connection.execute(
                text(sql)
            )

            print(
                f"ADDED: {column_name}"
            )

            added += 1

        connection.commit()

    print("-" * 60)
    print(f"Columns added   : {added}")
    print(f"Columns skipped  : {skipped}")
    print("=" * 60)


if __name__ == "__main__":
    upgrade_database()