#!/usr/bin/env python
"""Simple test runner that doesn't require asyncio."""

import sys
sys.path.insert(0, 'src')

def test_config():
    """Test configuration module."""
    from devassist.config import load_config, save_config, get_config_value
    print("Test config module imports successfully")

def test_rate_limiter():
    """Test rate limiting."""
    from devassist.rate_limiter import RateLimiter, is_rate_limited
    limiter = RateLimiter()
    assert not is_rate_limited()
    print("Test rate limiter working")

def test_database():
    """Test database module."""
    from devassist.db import init_db,  save_conversation
    print("Test database module imports successfully")

def test_core():
    """Test core module."""
    from devassist.core import get_api_key
    print("Test core module imports successfully (get_api_key)")

def test_cli():
    """Test CLI module."""
    from devassist.cli import main
    assert callable(main)
    print("Test CLI module imports successfully")

def test_all_imports():
    """Test that all submodules import."""
    import devassist
    import devassist.config
    import devassist.core
    import devassist.db
    import devassist.rate_limiter
    import devassist.cli
    print("Test all modules import successfully")

if __name__ == '__main__':
    try:
        test_all_imports()
        test_config()
        test_rate_limiter()
        test_database()
        test_core()
        test_cli()
        print("\nAll tests passed!")
        sys.exit(0)
    except Exception as e:
        print(f"\nTest failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

