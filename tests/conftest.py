import os
import pytest

def pytest_addoption(parser):
    parser.addoption(
        "--run-integration",
        action="store_true",
        default=False,
        help="Run integration tests (requires real services)"
    )
    parser.addoption(
        "--run-e2e",
        action="store_true",
        default=False,
        help="Run e2e tests"
    )

def pytest_collection_modifyitems(config, items):
    run_integration = config.getoption("--run-integration")
    run_e2e = config.getoption("--run-e2e")

    skip_integration = pytest.mark.skip(reason="need --run-integration to run")
    skip_e2e = pytest.mark.skip(reason="need --run-e2e to run")

    for item in items:
        if "integration" in item.keywords and not run_integration:
            item.add_marker(skip_integration)
        if "e2e" in item.keywords and not run_e2e:
            item.add_marker(skip_e2e)
