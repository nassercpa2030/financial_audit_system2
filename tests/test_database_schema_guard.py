from __future__ import annotations

import pytest
from unittest.mock import patch, MagicMock
from app.core.database_schema_guard import check_schema_compatibility, require_schema_compatibility


def test_check_schema_compatibility_success():
    """Test successful schema compatibility check."""
    with patch('app.core.database_schema_guard.engine') as mock_engine:
        mock_connection = MagicMock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        
        # Mock successful checks
        mock_connection.execute.side_effect = [
            MagicMock(scalar=lambda: True),  # alembic_version table exists
            MagicMock(scalar=lambda: True),  # users table exists
            MagicMock(scalar=lambda: True),  # organizations table exists
            MagicMock(scalar=lambda: True),  # engagement_files table exists
        ]
        
        result = check_schema_compatibility()
        assert result is True


def test_check_schema_compatibility_missing_alembic_table():
    """Test schema compatibility check fails when alembic_version table is missing."""
    with patch('app.core.database_schema_guard.engine') as mock_engine:
        mock_connection = MagicMock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        
        # Mock missing alembic_version table
        mock_connection.execute.return_value.scalar.return_value = False
        
        result = check_schema_compatibility()
        assert result is False


def test_check_schema_compatibility_missing_basic_table():
    """Test schema compatibility check fails when basic table is missing."""
    with patch('app.core.database_schema_guard.engine') as mock_engine:
        mock_connection = MagicMock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        
        # Mock alembic_version exists but users table missing
        mock_connection.execute.side_effect = [
            MagicMock(scalar=lambda: True),  # alembic_version table exists
            MagicMock(scalar=lambda: False),  # users table missing
        ]
        
        result = check_schema_compatibility()
        assert result is False


def test_check_schema_compatibility_database_error():
    """Test schema compatibility check fails with database error."""
    with patch('app.core.database_schema_guard.engine') as mock_engine:
        mock_engine.connect.side_effect = Exception("Database connection failed")
        
        result = check_schema_compatibility()
        assert result is False


def test_require_schema_compatibility_success():
    """Test require_schema_compatibility passes when schema is compatible."""
    with patch('app.core.database_schema_guard.check_schema_compatibility', return_value=True):
        # Should not raise any exception
        require_schema_compatibility()


def test_require_schema_compatibility_failure():
    """Test require_schema_compatibility raises RuntimeError when schema is incompatible."""
    with patch('app.core.database_schema_guard.check_schema_compatibility', return_value=False):
        with pytest.raises(RuntimeError, match="Database schema is not compatible"):
            require_schema_compatibility()
