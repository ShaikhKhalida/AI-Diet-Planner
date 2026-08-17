from sqlalchemy import text

from app.database import engine


NEW_COLUMNS = {
    "serving_unit": (
        "ALTER TABLE foods "
        "ADD COLUMN serving_unit VARCHAR "
        "DEFAULT 'serving'"
    ),

    "ingredients": (
        "ALTER TABLE foods "
        "ADD COLUMN ingredients VARCHAR "
        "DEFAULT ''"
    ),

    "grocery_category": (
        "ALTER TABLE foods "
        "ADD COLUMN grocery_category VARCHAR "
        "DEFAULT 'other'"
    ),

    "grocery_items": (
        "ALTER TABLE foods "
        "ADD COLUMN grocery_items VARCHAR "
        "DEFAULT ''"
    ),
}


def upgrade_database():

    print("=" * 60)
    print("FOOD DATABASE SCHEMA UPGRADE")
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