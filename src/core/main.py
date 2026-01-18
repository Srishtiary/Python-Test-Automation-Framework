import yaml
import os
import asyncio
from dotenv import load_dotenv
from src.api.client import APIClient
from src.core.executor import TestExecutor

load_dotenv()

with open("config/api_config.yaml", "r") as f:
    config = yaml.safe_load(f)

api = APIClient(
    base_url=config["api"]["base_url"],
    timeout=config["api"]["timeout"],
    retries=config["api"]["retry_count"]
)

username = os.getenv("AVI_USERNAME")
password = os.getenv("AVI_PASSWORD")

if not username or not password:
    print("Error: Please set AVI_USERNAME and AVI_PASSWORD in .env file")
    exit(1)

print("Registering user...")
api.register(username, password)

print("Logging in...")
api.authenticate(username, password)

print("\nRunning tests...")
test_executors = []

for test in config["test_cases"]:
    if test["enabled"]:
        test_executors.append(TestExecutor(api, test))

if test_executors:
    async def run_all_tests():
        tasks = [executor.run() for executor in test_executors]
        await asyncio.gather(*tasks)
    
    asyncio.run(run_all_tests())
    print("\nTests completed!")
else:
    print("No tests enabled")