"""Configuration management"""
import os
from dataclasses import dataclass
from dotenv import load_dotenv

@dataclass
class Config:
    """Application configuration"""
    qiniu_access_key: str
    qiniu_secret_key: str
    qiniu_bucket_name: str
    qiniu_region: str
    qiniu_endpoint_url: str
    deepseek_api_key: str
    
    @classmethod
    def from_env(cls):
        """Load configuration from environment variables"""
        load_dotenv()
        
        return cls(
            qiniu_access_key=os.getenv("QINIU_ACCESS_KEY"),
            qiniu_secret_key=os.getenv("QINIU_SECRET_KEY"),
            qiniu_bucket_name=os.getenv("QINIU_BUCKET_NAME"),
            qiniu_region=os.getenv("QINIU_REGION"),
            qiniu_endpoint_url=os.getenv("QINIU_ENDPOINT_URL"),
            deepseek_api_key=os.getenv("DEEPSEEK_API_KEY")
        )
    
    def validate(self) -> bool:
        """Validate that all required config is present"""
        required = [
            self.qiniu_access_key,
            self.qiniu_secret_key,
            self.qiniu_bucket_name,
            self.qiniu_region,
            self.qiniu_endpoint_url,
            self.deepseek_api_key
        ]
        return all(required)