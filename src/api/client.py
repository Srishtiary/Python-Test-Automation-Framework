import requests
import time


class APIClient:
    def __init__(self, base_url, timeout=30, retries=3):
        self.base_url = base_url
        self.timeout = timeout
        self.retries = retries
        self.token = None

    def register(self, username, password):
        url = f"{self.base_url}/register"
        payload = {
            "username": username,
            "password": password
        }
        
        try:
            response = requests.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            print(f"User '{username}' registered successfully")
            return True
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 409:
                print(f"User '{username}' already exists")
                return True
            else:
                print(f"Registration failed: {e}")
                raise

    def authenticate(self, username, password):
        url = f"{self.base_url}/login"
        
        try:
            response = requests.post(url, auth=(username, password), timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            self.token = data.get("token")
            print(f"Authentication successful")
            return True
            
        except Exception as e:
            print(f"Authentication failed: {e}")
            raise

    def _get_headers(self):
        if not self.token:
            raise Exception("Not authenticated. Please call authenticate() first")
        
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }

    def get(self, endpoint):
        url = f"{self.base_url}{endpoint}"
        
        for attempt in range(self.retries):
            try:
                response = requests.get(url, headers=self._get_headers(), timeout=self.timeout)
                
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 404:
                    raise Exception(f"Resource not found: {endpoint}")
                elif response.status_code == 401:
                    raise Exception("Authentication failed - token may be invalid")
                else:
                    response.raise_for_status()
                    
            except requests.exceptions.Timeout:
                if attempt < self.retries - 1:
                    print(f"Request timeout, retrying... (attempt {attempt + 1})")
                    time.sleep(1)
                else:
                    raise
            except Exception as e:
                if attempt < self.retries - 1:
                    print(f"Request failed, retrying... (attempt {attempt + 1})")
                    time.sleep(1)
                else:
                    raise

    def put(self, endpoint, payload):
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = requests.put(url, json=payload, headers=self._get_headers(), timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"PUT request failed: {e}")
            raise

    def get_tenants(self):
        return self.get("/api/tenant")
    
    def get_virtual_services(self):
        return self.get("/api/virtualservice")
    
    def get_service_engines(self):
        return self.get("/api/serviceengine")
    
    def get_virtual_service_by_uuid(self, vs_uuid):
        return self.get(f"/api/virtualservice/{vs_uuid}")
    
    def update_virtual_service(self, vs_uuid, payload):
        endpoint = f"/api/virtualservice/{vs_uuid}"
        return self.put(endpoint, payload)
    
    def find_vs_by_name(self, name):
        data = self.get_virtual_services()
        
        for vs in data.get("results", []):
            if vs.get("name") == name:
                return vs
        
        raise Exception(f"Virtual Service '{name}' not found")