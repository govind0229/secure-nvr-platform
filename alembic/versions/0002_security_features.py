"""Add security features: encrypted credentials, roles, audit logs

Revision ID: 0002_security_features
Revises: 0001_create_tables
Create Date: 2025-10-06

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import sqlite

# revision identifiers, used by Alembic.
revision = '0002_security_features'
down_revision = '0001_create_tables'
branch_labels = None
depends_on = None


def upgrade():
    # Add new columns to users table
    op.add_column('users', sa.Column('role', sa.String(), nullable=False, server_default='viewer'))
    op.add_column('users', sa.Column('last_login', sa.DateTime(timezone=True), nullable=True))
    
    # Add new columns to cameras table for encrypted credentials
    op.add_column('cameras', sa.Column('camera_host', sa.String(), nullable=True))
    op.add_column('cameras', sa.Column('camera_port', sa.Integer(), nullable=True, server_default='554'))
    op.add_column('cameras', sa.Column('camera_username_encrypted', sa.Text(), nullable=True))
    op.add_column('cameras', sa.Column('camera_password_encrypted', sa.Text(), nullable=True))
    op.add_column('cameras', sa.Column('stream_path', sa.String(), nullable=True, server_default='/stream1'))
    op.add_column('cameras', sa.Column('manufacturer', sa.String(), nullable=True))
    op.add_column('cameras', sa.Column('model', sa.String(), nullable=True))
    op.add_column('cameras', sa.Column('added_by', sa.Integer(), nullable=True))
    
    # Update existing cameras to have camera_host from rtsp_url
    # This is a simple migration - in production you'd parse the RTSP URL properly
    op.execute("UPDATE cameras SET camera_host = 'legacy' WHERE camera_host IS NULL")
    
    # Add foreign key for added_by
    with op.batch_alter_table('cameras') as batch_op:
        batch_op.create_foreign_key('fk_cameras_added_by', 'users', ['added_by'], ['id'])
    
    # Add new columns to recordings table
    op.add_column('recordings', sa.Column('recording_type', sa.String(), nullable=False, server_default='manual'))
    op.add_column('recordings', sa.Column('created_by', sa.Integer(), nullable=True))
    op.add_column('recordings', sa.Column('is_archived', sa.Boolean(), nullable=False, server_default='0'))
    op.add_column('recordings', sa.Column('notes', sa.Text(), nullable=True))
    
    # Add foreign key for created_by
    with op.batch_alter_table('recordings') as batch_op:
        batch_op.create_foreign_key('fk_recordings_created_by', 'users', ['created_by'], ['id'])
    
    # Create audit_logs table
    op.create_table('audit_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('action', sa.String(), nullable=False),
        sa.Column('resource_type', sa.String(), nullable=False),
        sa.Column('resource_id', sa.Integer(), nullable=True),
        sa.Column('details', sa.Text(), nullable=True),
        sa.Column('ip_address', sa.String(), nullable=True),
        sa.Column('user_agent', sa.String(), nullable=True),
        sa.Column('timestamp', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for performance
    op.create_index('ix_audit_logs_user_id', 'audit_logs', ['user_id'])
    op.create_index('ix_audit_logs_timestamp', 'audit_logs', ['timestamp'])
    op.create_index('ix_audit_logs_resource_type', 'audit_logs', ['resource_type'])


def downgrade():
    # Drop audit_logs table
    op.drop_index('ix_audit_logs_resource_type', table_name='audit_logs')
    op.drop_index('ix_audit_logs_timestamp', table_name='audit_logs')
    op.drop_index('ix_audit_logs_user_id', table_name='audit_logs')
    op.drop_table('audit_logs')
    
    # Remove columns from recordings
    with op.batch_alter_table('recordings') as batch_op:
        batch_op.drop_constraint('fk_recordings_created_by', type_='foreignkey')
        batch_op.drop_column('notes')
        batch_op.drop_column('is_archived')
        batch_op.drop_column('created_by')
        batch_op.drop_column('recording_type')
    
    # Remove columns from cameras
    with op.batch_alter_table('cameras') as batch_op:
        batch_op.drop_constraint('fk_cameras_added_by', type_='foreignkey')
        batch_op.drop_column('added_by')
        batch_op.drop_column('model')
        batch_op.drop_column('manufacturer')
        batch_op.drop_column('stream_path')
        batch_op.drop_column('camera_password_encrypted')
        batch_op.drop_column('camera_username_encrypted')
        batch_op.drop_column('camera_port')
        batch_op.drop_column('camera_host')
    
    # Remove columns from users
    op.drop_column('users', 'last_login')
    op.drop_column('users', 'role')
