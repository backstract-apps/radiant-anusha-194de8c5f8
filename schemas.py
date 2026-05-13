from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class BinAnalyticsSnapshots(BaseModel):
    bin_id: int
    snapshot_date: str
    total_requests: int
    get_count: int
    post_count: int
    put_count: int
    patch_count: int
    delete_count: int
    options_count: int
    head_count: int
    avg_size_bytes: Optional[float]=None
    created_at_dt: Any


class ReadBinAnalyticsSnapshots(BaseModel):
    bin_id: int
    snapshot_date: str
    total_requests: int
    get_count: int
    post_count: int
    put_count: int
    patch_count: int
    delete_count: int
    options_count: int
    head_count: int
    avg_size_bytes: Optional[float]=None
    created_at_dt: Any
    class Config:
        from_attributes = True


class Bins(BaseModel):
    user_id: int
    name: str
    endpoint_token: str
    is_active: int
    expires_at_dt: Optional[Any]=None
    created_at_dt: Any


class ReadBins(BaseModel):
    user_id: int
    name: str
    endpoint_token: str
    is_active: int
    expires_at_dt: Optional[Any]=None
    created_at_dt: Any
    class Config:
        from_attributes = True


class CapturedRequests(BaseModel):
    bin_id: int
    method: str
    path: str
    query_params: Optional[str]=None
    headers: str
    body_raw: Optional[str]=None
    body_parsed: Optional[str]=None
    content_type: Optional[str]=None
    caller_ip: str
    size_bytes: int
    received_at_dt: Any


class ReadCapturedRequests(BaseModel):
    bin_id: int
    method: str
    path: str
    query_params: Optional[str]=None
    headers: str
    body_raw: Optional[str]=None
    body_parsed: Optional[str]=None
    content_type: Optional[str]=None
    caller_ip: str
    size_bytes: int
    received_at_dt: Any
    class Config:
        from_attributes = True


class CustomResponses(BaseModel):
    bin_id: int
    status_code: int
    headers: Optional[str]=None
    body: Optional[str]=None
    content_type: str
    updated_at_dt: Optional[Any]=None


class ReadCustomResponses(BaseModel):
    bin_id: int
    status_code: int
    headers: Optional[str]=None
    body: Optional[str]=None
    content_type: str
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RequestTags(BaseModel):
    captured_request_id: int
    tag: str
    created_at_dt: Any


class ReadRequestTags(BaseModel):
    captured_request_id: int
    tag: str
    created_at_dt: Any
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBins(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    endpoint_token: str = Field(..., max_length=64)
    is_active: Union[int, float] = Field(...)
    expires_at_dt: Optional[str]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutBinsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    endpoint_token: str = Field(..., max_length=64)
    is_active: Union[int, float] = Field(...)
    expires_at_dt: Optional[str]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostBinAnalyticsSnapshots(BaseModel):
    bin_id: Union[int, float] = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    total_requests: Union[int, float] = Field(...)
    get_count: Union[int, float] = Field(...)
    post_count: Union[int, float] = Field(...)
    put_count: Union[int, float] = Field(...)
    patch_count: Union[int, float] = Field(...)
    delete_count: Union[int, float] = Field(...)
    options_count: Union[int, float] = Field(...)
    head_count: Union[int, float] = Field(...)
    avg_size_bytes: Optional[Any]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutBinAnalyticsSnapshotsId(BaseModel):
    id: str = Field(..., max_length=100)
    bin_id: Union[int, float] = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    total_requests: Union[int, float] = Field(...)
    get_count: Union[int, float] = Field(...)
    post_count: Union[int, float] = Field(...)
    put_count: Union[int, float] = Field(...)
    patch_count: Union[int, float] = Field(...)
    delete_count: Union[int, float] = Field(...)
    options_count: Union[int, float] = Field(...)
    head_count: Union[int, float] = Field(...)
    avg_size_bytes: Optional[Any]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostCapturedRequests(BaseModel):
    bin_id: Union[int, float] = Field(...)
    method: str = Field(..., max_length=10)
    path: str = Field(..., max_length=100)
    query_params: Optional[str]=None
    headers: str = Field(..., max_length=100)
    body_raw: Optional[str]=None
    body_parsed: Optional[str]=None
    content_type: Optional[str]=None
    caller_ip: str = Field(..., max_length=45)
    size_bytes: Union[int, float] = Field(...)
    received_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutCapturedRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    bin_id: Union[int, float] = Field(...)
    method: str = Field(..., max_length=10)
    path: str = Field(..., max_length=100)
    query_params: Optional[str]=None
    headers: str = Field(..., max_length=100)
    body_raw: Optional[str]=None
    body_parsed: Optional[str]=None
    content_type: Optional[str]=None
    caller_ip: str = Field(..., max_length=45)
    size_bytes: Union[int, float] = Field(...)
    received_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostCustomResponses(BaseModel):
    bin_id: Union[int, float] = Field(...)
    status_code: Union[int, float] = Field(...)
    headers: Optional[str]=None
    body: Optional[str]=None
    content_type: str = Field(..., max_length=100)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCustomResponsesId(BaseModel):
    id: str = Field(..., max_length=100)
    bin_id: Union[int, float] = Field(...)
    status_code: Union[int, float] = Field(...)
    headers: Optional[str]=None
    body: Optional[str]=None
    content_type: str = Field(..., max_length=100)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRequestTags(BaseModel):
    captured_request_id: Union[int, float] = Field(...)
    tag: str = Field(..., max_length=100)
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutRequestTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    captured_request_id: Union[int, float] = Field(...)
    tag: str = Field(..., max_length=100)
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBinsIdQueryParams(BaseModel):
    """Query parameter validation for get_bins_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBinsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bins_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBinAnalyticsSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_bin_analytics_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBinAnalyticsSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bin_analytics_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCapturedRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_captured_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCustomResponsesIdQueryParams(BaseModel):
    """Query parameter validation for get_custom_responses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCustomResponsesIdQueryParams(BaseModel):
    """Query parameter validation for delete_custom_responses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCapturedRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_captured_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRequestTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_request_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRequestTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_request_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
