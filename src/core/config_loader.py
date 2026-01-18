import os
import yaml
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


class ConfigLoader:
    def __init__(self, config_dir="config"):
        self.config_dir = Path(config_dir)
        self.configs = {}
    
    def load_all(self):
        for file_path in self.config_dir.glob("*.yaml"):
            with open(file_path, 'r') as file:
                self.configs[file_path.stem] = yaml.safe_load(file)
        return self.configs
    
    def get_api_config(self):
        return self.configs.get('api_config', {})
    
    def get_credentials(self):
        creds = self.configs.get("api_config", {}).get("credentials", {})
        
        username = creds.get("username", "")
        password = creds.get("password", "")
        
        if username.startswith("${") and username.endswith("}"):
            username = os.getenv(username[2:-1])
        
        if password.startswith("${") and password.endswith("}"):
            password = os.getenv(password[2:-1])
        
        if not username or not password:
            raise ValueError("Username or password not set in environment variables")
        
        return username, password
    
    def get_enabled_tests(self):
        test_data = self.configs.get('test_cases', {})
        return test_data.get('test_scenarios', [])
    
    def get_base_url(self):
        api_config = self.get_api_config()
        return api_config.get('api', {}).get('base_url', '')