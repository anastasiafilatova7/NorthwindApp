"""add orders status, idempotency, notifications

Revision ID: 974defa1845d
Revises: 003_seed_data
Create Date: 2026-12-22
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '974defa1845d'
down_revision = '003'  # проверь, что это последняя ревизия (может быть другое имя)
branch_labels = None
depends_on = None


def upgrade():
    # 1. Добавляем поля в orders
    op.add_column('orders', sa.Column('status', sa.String(20), server_default='new', nullable=False))
    op.add_column('orders', sa.Column('idempotency_key', sa.String(64), nullable=True))
    op.add_column('orders', sa.Column('approver_id', sa.SmallInteger(), nullable=True))
    op.add_column('orders', sa.Column('approval_comment', sa.Text(), nullable=True))

    # 2. Индекс по idempotency_key (для быстрого поиска дубликатов)
    op.create_index('ix_orders_idempotency_key', 'orders', ['idempotency_key'], unique=False)

    # 3. Таблица уведомлений
    op.create_table(
        'notifications',
        sa.Column('notification_id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('order_id', sa.SmallInteger(), nullable=False),
        sa.Column('recipient_role', sa.String(30), nullable=False),  # manager / boss / warehouse
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('status', sa.String(20), server_default='unread', nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    )
    op.create_index('ix_notifications_order_id', 'notifications', ['order_id'], unique=False)


def downgrade():
    op.drop_index('ix_notifications_order_id', table_name='notifications')
    op.drop_table('notifications')
    op.drop_index('ix_orders_idempotency_key', table_name='orders')
    op.drop_column('orders', 'approval_comment')
    op.drop_column('orders', 'approver_id')
    op.drop_column('orders', 'idempotency_key')
    op.drop_column('orders', 'status')
