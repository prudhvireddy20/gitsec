"""
Job Models for GPU Orchestration
Defines request/response schemas and job structures
"""

from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from datetime import datetime


class JobType(str, Enum):
    """GPU task types"""
    EMBEDDING = "embedding"
    CLUSTERING = "clustering"
    CLASSIFICATION = "classification"
    ENTITY_EXTRACTION = "entity_extraction"
    FOUNDATION_PIPELINE = "foundation_pipeline"


class JobStatus(str, Enum):
    """Job lifecycle statuses"""
    PENDING = "pending"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobPriority(str, Enum):
    """Job priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# ==================== REQUEST/RESPONSE MODELS ====================

class EmbeddingRequest(BaseModel):
    """Request for semantic embeddings"""
    texts: List[str] = Field(..., description="Texts to embed")
    model: str = Field(default="all-MiniLM-L6-v2", description="Sentence-transformer model")
    batch_size: int = Field(default=32, description="Processing batch size")


class ClusteringRequest(BaseModel):
    """Request for clustering task"""
    features: List[List[float]] = Field(..., description="Feature vectors")
    method: str = Field(default="hdbscan", description="Clustering method: hdbscan or kmeans")
    min_cluster_size: int = Field(default=2, description="Min cluster size for HDBSCAN")
    n_clusters: Optional[int] = Field(default=None, description="Number of clusters for KMeans")


class ClassificationRequest(BaseModel):
    """Request for zero-shot classification"""
    texts: List[str] = Field(..., description="Texts to classify")
    labels: List[str] = Field(..., description="Possible labels")
    model: str = Field(default="facebook/bart-large-mnli", description="Zero-shot model")


class FoundationPipelineRequest(BaseModel):
    """Request to run full foundation pipeline"""
    json_data: Dict[str, Any] = Field(..., description="Repository data JSON")
    domain: str = Field(..., description="Domain name (cybersecurity, AI/ML, etc)")
    user_metadata: Optional[Dict[str, Any]] = Field(default=None, description="Custom metadata")


class JobSubmission(BaseModel):
    """Generic job submission request"""
    job_type: JobType = Field(..., description="Type of GPU task")
    priority: JobPriority = Field(default=JobPriority.MEDIUM, description="Job priority")
    payload: Dict[str, Any] = Field(..., description="Task-specific payload")
    timeout_seconds: int = Field(default=3600, description="Max execution time")
    callback_url: Optional[str] = Field(default=None, description="Webhook for result notification")


class JobResponse(BaseModel):
    """Job creation response"""
    job_id: str = Field(..., description="Unique job identifier")
    status: JobStatus = Field(..., description="Current job status")
    created_at: datetime = Field(...)
    estimated_wait_minutes: int = Field(...)


class JobStatus_Model(BaseModel):
    """Job status query response"""
    job_id: str
    status: JobStatus
    job_type: JobType
    priority: JobPriority
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    progress_percent: int = Field(0, ge=0, le=100)
    status_message: str
    worker_id: Optional[str] = None


class JobResult(BaseModel):
    """Job result response"""
    job_id: str
    status: JobStatus
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    execution_time_seconds: float
    result_size_mb: float
    created_at: datetime
    completed_at: Optional[datetime]


class WorkerRegister(BaseModel):
    """GPU worker registration"""
    worker_id: str = Field(..., description="Unique worker identifier")
    gpu_type: str = Field(..., description="GPU model (V100, A100, L4, etc)")
    max_concurrent_jobs: int = Field(default=1, description="Max parallel jobs")
    supported_job_types: List[JobType] = Field(default=[JobType.EMBEDDING], description="Supported job types")
    location: Optional[str] = Field(None, description="Geographic location or environment")


class WorkerHeartbeat(BaseModel):
    """Worker health check"""
    worker_id: str
    status: str = "healthy"  # healthy, busy, degraded
    current_job_id: Optional[str] = None
    jobs_completed: int = 0
    uptime_seconds: int = 0
