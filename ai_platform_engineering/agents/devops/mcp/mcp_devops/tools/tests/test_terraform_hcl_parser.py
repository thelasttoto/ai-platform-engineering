from pathlib import Path

import pytest

from mcp_devops.tools import terraform as terraform_module


def _fixture_paths() -> list[Path]:
    fixtures_dir = Path(__file__).parent / "fixtures"
    return sorted(fixtures_dir.glob("*.tf"))


@pytest.mark.parametrize("terraform_path", _fixture_paths())
def test_process_terraform_configuration_with_hcl_parser_displays_memorydb(
    terraform_path, capsys
):
    terraform_module.MemoryDB["kubernetes"] = {}

    terraform_content = terraform_path.read_text()

    terraform_module._process_terraform_configuration_with_HCL_Parser(terraform_content)

    print(terraform_module.MemoryDB)
    captured = capsys.readouterr()

    assert "finance-production" in captured.out
    assert "finance-production" in terraform_module.MemoryDB["kubernetes"]

    namespace = terraform_module.MemoryDB["kubernetes"]["finance-production"]
    assert namespace.Name == "finance-production"

    found = False
    for resource in namespace.Resources:
        if (
            resource.Type == "kubernetes_config_map"
            and resource.Name == "bank-app-v1-config"
        ):
            found = True
            break
    assert found == True
