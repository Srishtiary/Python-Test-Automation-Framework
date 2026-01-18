import asyncio
from src.components.ssh_mock import mock_ssh
from src.components.rdp_mock import mock_rdp


class TestExecutor:
    def __init__(self, api_client, test_case):
        self.client = api_client
        self.test_case = test_case

    async def run(self):
        print(f"\nRunning Test: {self.test_case['name']}")

        for resource in self.test_case["stages"]["pre_fetch"]:
            print(f"Fetching {resource}")
            endpoint = f"/api/{resource}"
            data = self.client.get(endpoint)
            print(f"Found {len(data.get('results', []))} {resource}(s)")

        if self.test_case["stages"]["pre_validation"]["enabled"]:
            vs = self.client.find_vs_by_name(self.test_case["target_vs"])
            assert vs["enabled"] is True
            print("Pre-validation passed: Virtual Service is enabled")

        mock_ssh("service-engine-1")
        mock_rdp("service-engine-1")

        vs = self.client.find_vs_by_name(self.test_case["target_vs"])
        vs_uuid = vs["uuid"]  
        
        print(f"Disabling Virtual Service (UUID: {vs_uuid})...")
        result = self.client.update_virtual_service(
            vs_uuid,
            self.test_case["stages"]["task"]["payload"]
        )
        print(f"Virtual Service update response: enabled = {result.get('enabled')}")

        if self.test_case["stages"]["post_validation"]["enabled"]:

            print("Verifying Virtual Service is disabled...")
            vs_updated = self.client.get_virtual_service_by_uuid(vs_uuid)
            print(f"DEBUG: enabled = {vs_updated['enabled']}, type = {type(vs_updated['enabled'])}")
            
            assert vs_updated["enabled"] is False, f"Expected False but got {vs_updated['enabled']}"
            print("Post-validation passed: Virtual Service is disabled")