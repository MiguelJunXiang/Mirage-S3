"""S3 workspace management"""
from mirage import Workspace, MountMode
from mirage.resource.s3 import S3Resource, S3Config
from config.settings import Config

class S3Workspace:
    def __init__(self):
        self.config = Config.from_env()
        self.workspace = None
    
    def connect(self):  # Synchronous - NO network calls
        """Initialize connection to S3 (doesn't test)"""
        s3_config = S3Config(
            bucket=self.config.qiniu_bucket_name,
            region=self.config.qiniu_region,
            aws_access_key_id=self.config.qiniu_access_key,
            aws_secret_access_key=self.config.qiniu_secret_key,
            endpoint_url=self.config.qiniu_endpoint_url,
            path_style=True,
        )
        
        resource = S3Resource(s3_config)
        self.workspace = Workspace(
            {"/s3/": resource}, 
            mode=MountMode.EXEC
        )
        return self.workspace
    
    async def execute(self, command: str):
        """Execute command in workspace"""
        if not self.workspace:
            self.connect()
        return await self.workspace.execute(command)