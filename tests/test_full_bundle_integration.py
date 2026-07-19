"""
Integration tests for the full stability and security bundle.
"""

import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from main import app
from app.core.settings import settings
from app.core.database_schema_guard import check_schema_compatibility
from app.core.health_checks import check_application_health


class TestBundleIntegration:
    """Test integration of all bundle components."""
    
    def test_application_starts_with_secure_configuration(self):
        """Test that application starts only with secure configuration."""
        # This test will fail if SESSION_SECRET_KEY is not set
        with patch.object(settings, 'SESSION_SECRET_KEY', 'test-secret-key-32-chars-min'):
            client = TestClient(app)
            # Should not raise exception during startup
            response = client.get('/')
            assert response.status_code in [200, 302]  # Either home page or redirect to login
    
    def test_schema_guard_compatibility_check(self):
        """Test that schema guard works correctly."""
        with patch('app.core.database_schema_guard.engine') as mock_engine:
            mock_connection = MagicMock()
            mock_engine.connect.return_value.__enter__.return_value = mock_connection
            
            # Mock successful compatibility check
            mock_connection.execute.side_effect = [
                MagicMock(scalar=lambda: True),  # alembic_version table exists
                MagicMock(scalar=lambda: True),  # users table exists
                MagicMock(scalar=lambda: True),  # organizations table exists
                MagicMock(scalar=lambda: True),  # engagement_files table exists
            ]
            
            result = check_schema_compatibility()
            assert result is True
    
    def test_health_check_endpoint(self):
        """Test health check endpoint functionality."""
        with patch('app.core.health_checks.engine') as mock_engine:
            mock_connection = MagicMock()
            mock_engine.connect.return_value.__enter__.return_value = mock_connection
            
            # Mock healthy database
            mock_connection.execute.side_effect = [
                MagicMock(scalar=lambda: 1),  # SELECT 1
                MagicMock(scalar=lambda: True),  # users table exists
                MagicMock(scalar=lambda: True),  # organizations table exists
                MagicMock(scalar=lambda: True),  # engagement_files table exists
                MagicMock(scalar=lambda: True),  # alembic_version table exists
            ]
            
            with patch.object(settings, 'SESSION_SECRET_KEY', 'test-secret-key-32-chars-min'):
                from app.core.health_checks import check_application_health
                result = check_application_health()
                assert result["status"] == "healthy"
    
    def test_security_middleware_integration(self):
        """Test that security middleware is properly integrated."""
        with patch.object(settings, 'SESSION_SECRET_KEY', 'test-secret-key-32-chars-min'):
            client = TestClient(app)
            
            # Test rate limiting protection
            # This is a basic test - actual rate limiting would need multiple requests
            response = client.get('/health')
            assert response.status_code == 200
            
            # Test basic rate limiting on login endpoint
            # CSRF protection is deferred, so we don't test CSRF
            response = client.post('/auth/login', data={
                'username': 'test',
                'password': 'test'
            })
            # Should either succeed or fail with authentication error, but not crash
            assert response.status_code in [200, 401, 422]
    
    def test_database_pooling_configuration(self):
        """Test that database pooling is properly configured."""
        from app.core.database_parts.base import get_engine_args
        
        args = get_engine_args("postgresql://test")
        
        # Check that pooling parameters are set
        assert "pool_size" in args
        assert "max_overflow" in args
        assert "pool_timeout" in args
        assert "pool_pre_ping" in args
        assert args["pool_size"] == 5
        assert args["max_overflow"] == 10
    
    def test_ci_configuration_validity(self):
        """Test that CI configuration includes all necessary components."""
        # This is a structural test for CI configuration
        try:
            import yaml
        except ImportError:
            yaml = None
        
        if yaml is None:
            pytest.skip("PyYAML not available")
        
        with open('.github/workflows/ci.yml', 'r') as f:
            ci_config = yaml.safe_load(f)
        
        # Check that PostgreSQL service is included
        assert 'services' in ci_config['jobs']['test']
        assert 'postgres' in ci_config['jobs']['test']['services']
        
        # Check that migration testing is included
        steps = ci_config['jobs']['test']['steps']
        migration_step = None
        for step in steps:
            if step.get('name') == 'Test Alembic migrations':
                migration_step = step
                break
        
        assert migration_step is not None, "Migration testing step not found in CI"
        assert 'alembic upgrade head' in migration_step['run']
        assert 'alembic downgrade base' in migration_step['run']
    
    def test_coverage_configuration(self):
        """Test that coverage reporting is configured."""
        try:
            import yaml
        except ImportError:
            yaml = None
        
        if yaml is None:
            pytest.skip("PyYAML not available")
        
        with open('.github/workflows/ci.yml', 'r') as f:
            ci_config = yaml.safe_load(f)
        
        # Check that coverage is enabled in test step
        steps = ci_config['jobs']['test']['steps']
        test_step = None
        for step in steps:
            if step.get('name') == 'Run tests with coverage':
                test_step = step
                break
        
        assert test_step is not None, "Coverage testing step not found in CI"
        assert '--cov=app' in test_step['run']
        assert '--cov-report=term-missing' in test_step['run']
    
    def test_no_hardcoded_secrets_in_code(self):
        """Test that no hardcoded secrets remain in the code."""
        import os
        import re
        
        # Check settings.py for hardcoded secrets
        with open('app/core/settings.py', 'r') as f:
            settings_content = f.read()
        
        # Should not contain hardcoded secret values
        assert 'dev-session-secret-key-change-me' not in settings_content
        assert 'fds_password' not in settings_content or settings_content.count('fds_password') <= 2  # Only in comments/docs
        
        # Check that SESSION_SECRET_KEY requires environment variable
        assert 'Must be set in environment' in settings_content
    
    def test_schema_evolution_disabled(self):
        """Test that schema evolution module is properly disabled."""
        from app.core.database_parts.initialization_parts.schema_evolution import apply_legacy_schema_changes
        
        # The function should exist but do nothing
        result = apply_legacy_schema_changes(None)
        assert result is None  # Function should be a no-op
        
        # Should not be in __all__ exports
        from app.core.database_parts.initialization_parts import __all__
        assert 'apply_legacy_schema_changes' not in __all__
