
from sqlalchemy import text
from backend.core.database import engine


def main():
    with engine.connect() as conn:
        existing = conn.execute(text("""
            SELECT COUNT(*)
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'analysis_history'
              AND COLUMN_NAME = 'user_sequence'
        """)).scalar_one()

        if existing:
            print("Cot user_sequence da ton tai.")
            print("Dung migration de tranh ghi de du lieu.")
            return

        total_before = conn.execute(text("""
            SELECT COUNT(*) FROM analysis_history
        """)).scalar_one()

        print("So lich su truoc migration:", total_before)

    # MySQL DDL có implicit commit.
    # Chỉ chạy khi đã sao lưu database và dừng API.
    with engine.begin() as conn:
        conn.execute(text("""
            ALTER TABLE analysis_history
            ADD COLUMN user_sequence BIGINT NULL
        """))

        conn.execute(text("""
            CREATE TABLE analysis_sequence_counters (
                user_id BIGINT NOT NULL PRIMARY KEY,
                last_sequence BIGINT NOT NULL,
                CONSTRAINT fk_analysis_counter_user
                    FOREIGN KEY (user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            ) ENGINE=InnoDB
        """))

        conn.execute(text("""
            UPDATE analysis_history AS h
            JOIN (
                SELECT
                    id,
                    ROW_NUMBER() OVER (
                        PARTITION BY user_id
                        ORDER BY created_at ASC, id ASC
                    ) AS seq
                FROM analysis_history
            ) AS numbered ON numbered.id = h.id
            SET h.user_sequence = numbered.seq
        """))

        conn.execute(text("""
            INSERT INTO analysis_sequence_counters
                (user_id, last_sequence)
            SELECT user_id, MAX(user_sequence)
            FROM analysis_history
            GROUP BY user_id
        """))

        conn.execute(text("""
            ALTER TABLE analysis_history
            MODIFY COLUMN user_sequence BIGINT NOT NULL,
            ADD CONSTRAINT uq_analysis_user_sequence
                UNIQUE (user_id, user_sequence)
        """))

    with engine.connect() as conn:
        rows = conn.execute(text("""
            SELECT
                user_id,
                COUNT(*) AS total,
                MIN(user_sequence) AS first_seq,
                MAX(user_sequence) AS last_seq
            FROM analysis_history
            GROUP BY user_id
            ORDER BY user_id
        """)).mappings().all()

        print("\nKET QUA MIGRATION")
        for row in rows:
            print(
                f"User {row['user_id']}: "
                f"{row['total']} lich su, "
                f"sequence #{row['first_seq']} "
                f"den #{row['last_seq']}"
            )

        total_after = conn.execute(text("""
            SELECT COUNT(*) FROM analysis_history
        """)).scalar_one()

        print("\nTruoc:", total_before)
        print("Sau:", total_after)

        if total_before != total_after:
            raise RuntimeError(
                "So luong lich su thay doi sau migration!"
            )

        print("MIGRATION COMPLETED")


if __name__ == "__main__":
    main()
