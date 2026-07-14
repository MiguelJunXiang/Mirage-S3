"""Configuration settings"""
import os
from dotenv import load_dotenv

load_dotenv()  # Load .env file

class Config:
    def __init__(self):
        self.qiniu_access_key = os.getenv('QINIU_ACCESS_KEY')
        self.qiniu_secret_key = os.getenv('QINIU_SECRET_KEY')
        self.qiniu_bucket_name = os.getenv('QINIU_BUCKET_NAME')
        self.qiniu_region = os.getenv('QINIU_REGION')
        self.qiniu_endpoint_url = os.getenv('QINIU_ENDPOINT_URL')
        self.deepseek_api_key = os.getenv('DEEPSEEK_API_KEY')
    
    @classmethod
    def from_env(cls):
        """Create config from environment variables"""
        return cls()