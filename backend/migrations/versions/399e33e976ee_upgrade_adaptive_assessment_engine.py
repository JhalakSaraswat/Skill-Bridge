
"""upgrade adaptive assessment engine

Revision ID: 399e33e976ee
Revises:
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "399e33e976ee"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # 1. Create the table that stores questions assigned to each attempt.
    op.create_table(
        "assessment_attempt_questions",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("attempt_id", sa.Integer(), nullable=False),
        sa.Column("question_id", sa.Integer(), nullable=False),
        sa.Column("question_order", sa.Integer(), nullable=False),
        sa.Column(
            "difficulty_at_assignment",
            sa.String(30),
            nullable=True,
            server_default="basic",
        ),
        sa.Column("option_order", sa.JSON(), nullable=True),
        sa.ForeignKeyConstraint(
            ["attempt_id"], ["assessment_attempts.id"]
        ),
        sa.ForeignKeyConstraint(
            ["question_id"], ["assessment_questions.id"]
        ),
        sa.UniqueConstraint(
            "attempt_id",
            "question_id",
            name="uq_attempt_question",
        ),
        sa.UniqueConstraint(
            "attempt_id",
            "question_order",
            name="uq_attempt_question_order",
        ),
    )

    op.create_index(
        "ix_assessment_attempt_questions_id",
        "assessment_attempt_questions",
        ["id"],
        unique=False,
    )

    # 2. Add coding evaluation fields to answers.
    # Batch mode allows SQLite to rebuild the table safely.
    with op.batch_alter_table(
        "assessment_answers",
        recreate="always",
    ) as batch_op:

        batch_op.add_column(
            sa.Column("code_submission", sa.Text(), nullable=True)
        )

        batch_op.add_column(
            sa.Column(
                "evaluation_status",
                sa.String(30),
                nullable=True,
            )
        )

        batch_op.add_column(
            sa.Column("passed_tests", sa.Integer(), nullable=True)
        )

        batch_op.add_column(
            sa.Column("total_tests", sa.Integer(), nullable=True)
        )

        batch_op.add_column(
            sa.Column("execution_time_ms", sa.Float(), nullable=True)
        )

        batch_op.add_column(
            sa.Column("feedback", sa.Text(), nullable=True)
        )

        batch_op.add_column(
            sa.Column(
                "submitted_at",
                sa.DateTime(timezone=True),
                nullable=True,
                server_default=sa.text("CURRENT_TIMESTAMP"),
            )
        )

    # 3. Add adaptive difficulty tracking to attempts.
    with op.batch_alter_table(
        "assessment_attempts",
        recreate="always",
    ) as batch_op:

        batch_op.add_column(
            sa.Column(
                "current_difficulty",
                sa.String(30),
                nullable=True,
                server_default="basic",
            )
        )

        batch_op.add_column(
            sa.Column(
                "highest_difficulty_reached",
                sa.String(30),
                nullable=True,
                server_default="basic",
            )
        )

    # 4. Add new question fields.
    # Keep server defaults for non-null fields. This allows SQLite
    # to populate existing records during the table rebuild.
    with op.batch_alter_table(
        "assessment_questions",
        recreate="always",
    ) as batch_op:

        batch_op.add_column(
            sa.Column(
                "question_type",
                sa.String(30),
                nullable=False,
                server_default="mcq",
            )
        )

        batch_op.add_column(
            sa.Column(
                "difficulty_level",
                sa.String(30),
                nullable=False,
                server_default="basic",
            )
        )

        batch_op.add_column(
            sa.Column("topic", sa.String(150), nullable=True)
        )

        batch_op.add_column(
            sa.Column("subtopic", sa.String(150), nullable=True)
        )

        batch_op.add_column(
            sa.Column(
                "marks",
                sa.Integer(),
                nullable=True,
                server_default="1",
            )
        )

        batch_op.add_column(
            sa.Column(
                "programming_language",
                sa.String(30),
                nullable=True,
            )
        )

        batch_op.add_column(
            sa.Column("starter_code", sa.Text(), nullable=True)
        )

        batch_op.add_column(
            sa.Column("sample_input", sa.Text(), nullable=True)
        )

        batch_op.add_column(
            sa.Column("sample_output", sa.Text(), nullable=True)
        )

        batch_op.add_column(
            sa.Column("test_cases", sa.JSON(), nullable=True)
        )

        batch_op.add_column(
            sa.Column(
                "is_active",
                sa.Boolean(),
                nullable=False,
                server_default=sa.text("1"),
            )
        )

        batch_op.add_column(
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=True,
                server_default=sa.text("CURRENT_TIMESTAMP"),
            )
        )

        # Coding questions do not require MCQ options.
        batch_op.alter_column(
            "option_a",
            existing_type=sa.String(300),
            nullable=True,
        )

        batch_op.alter_column(
            "option_b",
            existing_type=sa.String(300),
            nullable=True,
        )

        batch_op.alter_column(
            "option_c",
            existing_type=sa.String(300),
            nullable=True,
        )

        batch_op.alter_column(
            "option_d",
            existing_type=sa.String(300),
            nullable=True,
        )

        batch_op.alter_column(
            "correct_option",
            existing_type=sa.String(1),
            nullable=True,
        )


def downgrade() -> None:

    # 1. Restore original question constraints and remove new fields.
    with op.batch_alter_table(
        "assessment_questions",
        recreate="always",
    ) as batch_op:

        batch_op.alter_column(
            "option_a",
            existing_type=sa.String(300),
            nullable=False,
        )

        batch_op.alter_column(
            "option_b",
            existing_type=sa.String(300),
            nullable=False,
        )

        batch_op.alter_column(
            "option_c",
            existing_type=sa.String(300),
            nullable=False,
        )

        batch_op.alter_column(
            "option_d",
            existing_type=sa.String(300),
            nullable=False,
        )

        batch_op.alter_column(
            "correct_option",
            existing_type=sa.String(1),
            nullable=False,
        )

        batch_op.drop_column("created_at")
        batch_op.drop_column("is_active")
        batch_op.drop_column("test_cases")
        batch_op.drop_column("sample_output")
        batch_op.drop_column("sample_input")
        batch_op.drop_column("starter_code")
        batch_op.drop_column("programming_language")
        batch_op.drop_column("marks")
        batch_op.drop_column("subtopic")
        batch_op.drop_column("topic")
        batch_op.drop_column("difficulty_level")
        batch_op.drop_column("question_type")

    # 2. Remove adaptive attempt fields.
    with op.batch_alter_table(
        "assessment_attempts",
        recreate="always",
    ) as batch_op:

        batch_op.drop_column("highest_difficulty_reached")
        batch_op.drop_column("current_difficulty")

    # 3. Remove coding answer fields.
    with op.batch_alter_table(
        "assessment_answers",
        recreate="always",
    ) as batch_op:

        batch_op.drop_column("submitted_at")
        batch_op.drop_column("feedback")
        batch_op.drop_column("execution_time_ms")
        batch_op.drop_column("total_tests")
        batch_op.drop_column("passed_tests")
        batch_op.drop_column("evaluation_status")
        batch_op.drop_column("code_submission")

    # 4. Remove attempt-question table.
    op.drop_index(
        "ix_assessment_attempt_questions_id",
        table_name="assessment_attempt_questions",
    )

    op.drop_table("assessment_attempt_questions")
