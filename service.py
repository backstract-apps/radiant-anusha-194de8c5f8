from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJha3NoYXkuc2hhcm1hQG5vdm9zdGFjay5jb20iLCAidXNlcl9pZCI6ICJhMjcyYWE1NjBmZjk0NDI5YTNmNjliN2Q1OTc2MDk3NSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJBa3NoYXkgU2hhcm1hIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzc5MTk4MDI5LCAiZXhwaXJ5X3RpbWUiOiAxNzc5MTk4MDI5fcQ6wg5boGBKFMxpwBEcQu1qALA2v9-93dz8Jzo_3yR6YOpOvwv8F0q82uxRcmjfePX-2wmM-_WTqviChDDocQc",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_01fd30932db74f78b6c835a8d13ca59f",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def get_bins(
    request: Request,
    db: Session,
):

    query = db.query(models.Bins)

    bins_all = query.all()
    bins_all = [new_data.to_dict() for new_data in bins_all] if bins_all else bins_all

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bins_all": bins_all},
    }
    return res


async def get_bins_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bins)
    query = query.filter(and_(models.Bins.id == id))

    bins_one = query.first()

    bins_one = (
        (bins_one.to_dict() if hasattr(bins_one, "to_dict") else vars(bins_one))
        if bins_one
        else bins_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bins_one": bins_one},
    }
    return res


async def post_bins(
    request: Request,
    db: Session,
    raw_data: schemas.PostBins,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    endpoint_token: str = raw_data.endpoint_token
    is_active: Union[int, float] = raw_data.is_active
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "endpoint_token": endpoint_token,
    }
    new_bins = models.Bins(**record_to_be_added)
    db.add(new_bins)
    db.commit()
    db.refresh(new_bins)
    bins_inserted_record = new_bins.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bins_inserted_record": bins_inserted_record},
    }
    return res


async def put_bins_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBinsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    endpoint_token: str = raw_data.endpoint_token
    is_active: Union[int, float] = raw_data.is_active
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Bins)
    query = query.filter(and_(models.Bins.id == id))
    bins_edited_record = query.first()

    if bins_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "endpoint_token": endpoint_token,
        }.items():
            setattr(bins_edited_record, key, value)

        db.commit()

        db.refresh(bins_edited_record)

        bins_edited_record = (
            bins_edited_record.to_dict()
            if hasattr(bins_edited_record, "to_dict")
            else vars(bins_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bins_edited_record": bins_edited_record},
    }
    return res


async def delete_bins_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bins)
    query = query.filter(and_(models.Bins.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bins_deleted = record_to_delete.to_dict()
    else:
        bins_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bins_deleted": bins_deleted},
    }
    return res


async def get_bin_analytics_snapshots(
    request: Request,
    db: Session,
):

    query = db.query(models.BinAnalyticsSnapshots)

    bin_analytics_snapshots_all = query.all()
    bin_analytics_snapshots_all = (
        [new_data.to_dict() for new_data in bin_analytics_snapshots_all]
        if bin_analytics_snapshots_all
        else bin_analytics_snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bin_analytics_snapshots_all": bin_analytics_snapshots_all},
    }
    return res


async def get_bin_analytics_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BinAnalyticsSnapshots)
    query = query.filter(and_(models.BinAnalyticsSnapshots.id == id))

    bin_analytics_snapshots_one = query.first()

    bin_analytics_snapshots_one = (
        (
            bin_analytics_snapshots_one.to_dict()
            if hasattr(bin_analytics_snapshots_one, "to_dict")
            else vars(bin_analytics_snapshots_one)
        )
        if bin_analytics_snapshots_one
        else bin_analytics_snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bin_analytics_snapshots_one": bin_analytics_snapshots_one},
    }
    return res


async def post_bin_analytics_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostBinAnalyticsSnapshots,
):
    bin_id: Union[int, float] = raw_data.bin_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    total_requests: Union[int, float] = raw_data.total_requests
    get_count: Union[int, float] = raw_data.get_count
    post_count: Union[int, float] = raw_data.post_count
    put_count: Union[int, float] = raw_data.put_count
    patch_count: Union[int, float] = raw_data.patch_count
    delete_count: Union[int, float] = raw_data.delete_count
    options_count: Union[int, float] = raw_data.options_count
    head_count: Union[int, float] = raw_data.head_count
    avg_size_bytes: float = raw_data.avg_size_bytes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "bin_id": bin_id,
        "get_count": get_count,
        "put_count": put_count,
        "head_count": head_count,
        "post_count": post_count,
        "patch_count": patch_count,
        "delete_count": delete_count,
        "created_at_dt": created_at_dt,
        "options_count": options_count,
        "snapshot_date": snapshot_date,
        "avg_size_bytes": avg_size_bytes,
        "total_requests": total_requests,
    }
    new_bin_analytics_snapshots = models.BinAnalyticsSnapshots(**record_to_be_added)
    db.add(new_bin_analytics_snapshots)
    db.commit()
    db.refresh(new_bin_analytics_snapshots)
    bin_analytics_snapshots_inserted_record = new_bin_analytics_snapshots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "bin_analytics_snapshots_inserted_record": bin_analytics_snapshots_inserted_record
        },
    }
    return res


async def put_bin_analytics_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBinAnalyticsSnapshotsId,
):
    id: str = raw_data.id
    bin_id: Union[int, float] = raw_data.bin_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    total_requests: Union[int, float] = raw_data.total_requests
    get_count: Union[int, float] = raw_data.get_count
    post_count: Union[int, float] = raw_data.post_count
    put_count: Union[int, float] = raw_data.put_count
    patch_count: Union[int, float] = raw_data.patch_count
    delete_count: Union[int, float] = raw_data.delete_count
    options_count: Union[int, float] = raw_data.options_count
    head_count: Union[int, float] = raw_data.head_count
    avg_size_bytes: float = raw_data.avg_size_bytes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BinAnalyticsSnapshots)
    query = query.filter(and_(models.BinAnalyticsSnapshots.id == id))
    bin_analytics_snapshots_edited_record = query.first()

    if bin_analytics_snapshots_edited_record:
        for key, value in {
            "id": id,
            "bin_id": bin_id,
            "get_count": get_count,
            "put_count": put_count,
            "head_count": head_count,
            "post_count": post_count,
            "patch_count": patch_count,
            "delete_count": delete_count,
            "created_at_dt": created_at_dt,
            "options_count": options_count,
            "snapshot_date": snapshot_date,
            "avg_size_bytes": avg_size_bytes,
            "total_requests": total_requests,
        }.items():
            setattr(bin_analytics_snapshots_edited_record, key, value)

        db.commit()

        db.refresh(bin_analytics_snapshots_edited_record)

        bin_analytics_snapshots_edited_record = (
            bin_analytics_snapshots_edited_record.to_dict()
            if hasattr(bin_analytics_snapshots_edited_record, "to_dict")
            else vars(bin_analytics_snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "bin_analytics_snapshots_edited_record": bin_analytics_snapshots_edited_record
        },
    }
    return res


async def delete_bin_analytics_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BinAnalyticsSnapshots)
    query = query.filter(and_(models.BinAnalyticsSnapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bin_analytics_snapshots_deleted = record_to_delete.to_dict()
    else:
        bin_analytics_snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bin_analytics_snapshots_deleted": bin_analytics_snapshots_deleted},
    }
    return res


async def get_captured_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.CapturedRequests)

    captured_requests_all = query.all()
    captured_requests_all = (
        [new_data.to_dict() for new_data in captured_requests_all]
        if captured_requests_all
        else captured_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"captured_requests_all": captured_requests_all},
    }
    return res


async def get_captured_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CapturedRequests)
    query = query.filter(and_(models.CapturedRequests.id == id))

    captured_requests_one = query.first()

    captured_requests_one = (
        (
            captured_requests_one.to_dict()
            if hasattr(captured_requests_one, "to_dict")
            else vars(captured_requests_one)
        )
        if captured_requests_one
        else captured_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"captured_requests_one": captured_requests_one},
    }
    return res


async def post_captured_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostCapturedRequests,
):
    bin_id: Union[int, float] = raw_data.bin_id
    method: str = raw_data.method
    path: str = raw_data.path
    query_params: str = raw_data.query_params
    headers: str = raw_data.headers
    body_raw: str = raw_data.body_raw
    body_parsed: str = raw_data.body_parsed
    content_type: str = raw_data.content_type
    caller_ip: str = raw_data.caller_ip
    size_bytes: Union[int, float] = raw_data.size_bytes
    received_at_dt: str = convert_to_datetime(raw_data.received_at_dt)

    record_to_be_added = {
        "path": path,
        "bin_id": bin_id,
        "method": method,
        "headers": headers,
        "body_raw": body_raw,
        "caller_ip": caller_ip,
        "size_bytes": size_bytes,
        "body_parsed": body_parsed,
        "content_type": content_type,
        "query_params": query_params,
        "received_at_dt": received_at_dt,
    }
    new_captured_requests = models.CapturedRequests(**record_to_be_added)
    db.add(new_captured_requests)
    db.commit()
    db.refresh(new_captured_requests)
    captured_requests_inserted_record = new_captured_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "captured_requests_inserted_record": captured_requests_inserted_record
        },
    }
    return res


async def put_captured_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCapturedRequestsId,
):
    id: str = raw_data.id
    bin_id: Union[int, float] = raw_data.bin_id
    method: str = raw_data.method
    path: str = raw_data.path
    query_params: str = raw_data.query_params
    headers: str = raw_data.headers
    body_raw: str = raw_data.body_raw
    body_parsed: str = raw_data.body_parsed
    content_type: str = raw_data.content_type
    caller_ip: str = raw_data.caller_ip
    size_bytes: Union[int, float] = raw_data.size_bytes
    received_at_dt: str = convert_to_datetime(raw_data.received_at_dt)

    query = db.query(models.CapturedRequests)
    query = query.filter(and_(models.CapturedRequests.id == id))
    captured_requests_edited_record = query.first()

    if captured_requests_edited_record:
        for key, value in {
            "id": id,
            "path": path,
            "bin_id": bin_id,
            "method": method,
            "headers": headers,
            "body_raw": body_raw,
            "caller_ip": caller_ip,
            "size_bytes": size_bytes,
            "body_parsed": body_parsed,
            "content_type": content_type,
            "query_params": query_params,
            "received_at_dt": received_at_dt,
        }.items():
            setattr(captured_requests_edited_record, key, value)

        db.commit()

        db.refresh(captured_requests_edited_record)

        captured_requests_edited_record = (
            captured_requests_edited_record.to_dict()
            if hasattr(captured_requests_edited_record, "to_dict")
            else vars(captured_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"captured_requests_edited_record": captured_requests_edited_record},
    }
    return res


async def get_custom_responses(
    request: Request,
    db: Session,
):

    query = db.query(models.CustomResponses)

    custom_responses_all = query.all()
    custom_responses_all = (
        [new_data.to_dict() for new_data in custom_responses_all]
        if custom_responses_all
        else custom_responses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"custom_responses_all": custom_responses_all},
    }
    return res


async def get_custom_responses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CustomResponses)
    query = query.filter(and_(models.CustomResponses.id == id))

    custom_responses_one = query.first()

    custom_responses_one = (
        (
            custom_responses_one.to_dict()
            if hasattr(custom_responses_one, "to_dict")
            else vars(custom_responses_one)
        )
        if custom_responses_one
        else custom_responses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"custom_responses_one": custom_responses_one},
    }
    return res


async def post_custom_responses(
    request: Request,
    db: Session,
    raw_data: schemas.PostCustomResponses,
):
    bin_id: Union[int, float] = raw_data.bin_id
    status_code: Union[int, float] = raw_data.status_code
    headers: str = raw_data.headers
    body: str = raw_data.body
    content_type: str = raw_data.content_type
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "body": body,
        "bin_id": bin_id,
        "headers": headers,
        "status_code": status_code,
        "content_type": content_type,
        "updated_at_dt": updated_at_dt,
    }
    new_custom_responses = models.CustomResponses(**record_to_be_added)
    db.add(new_custom_responses)
    db.commit()
    db.refresh(new_custom_responses)
    custom_responses_inserted_record = new_custom_responses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"custom_responses_inserted_record": custom_responses_inserted_record},
    }
    return res


async def put_custom_responses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCustomResponsesId,
):
    id: str = raw_data.id
    bin_id: Union[int, float] = raw_data.bin_id
    status_code: Union[int, float] = raw_data.status_code
    headers: str = raw_data.headers
    body: str = raw_data.body
    content_type: str = raw_data.content_type
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CustomResponses)
    query = query.filter(and_(models.CustomResponses.id == id))
    custom_responses_edited_record = query.first()

    if custom_responses_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "bin_id": bin_id,
            "headers": headers,
            "status_code": status_code,
            "content_type": content_type,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(custom_responses_edited_record, key, value)

        db.commit()

        db.refresh(custom_responses_edited_record)

        custom_responses_edited_record = (
            custom_responses_edited_record.to_dict()
            if hasattr(custom_responses_edited_record, "to_dict")
            else vars(custom_responses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"custom_responses_edited_record": custom_responses_edited_record},
    }
    return res


async def delete_custom_responses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CustomResponses)
    query = query.filter(and_(models.CustomResponses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        custom_responses_deleted = record_to_delete.to_dict()
    else:
        custom_responses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"custom_responses_deleted": custom_responses_deleted},
    }
    return res


async def delete_captured_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CapturedRequests)
    query = query.filter(and_(models.CapturedRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        captured_requests_deleted = record_to_delete.to_dict()
    else:
        captured_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"captured_requests_deleted": captured_requests_deleted},
    }
    return res


async def get_request_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.RequestTags)

    request_tags_all = query.all()
    request_tags_all = (
        [new_data.to_dict() for new_data in request_tags_all]
        if request_tags_all
        else request_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"request_tags_all": request_tags_all},
    }
    return res


async def get_request_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RequestTags)
    query = query.filter(and_(models.RequestTags.id == id))

    request_tags_one = query.first()

    request_tags_one = (
        (
            request_tags_one.to_dict()
            if hasattr(request_tags_one, "to_dict")
            else vars(request_tags_one)
        )
        if request_tags_one
        else request_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"request_tags_one": request_tags_one},
    }
    return res


async def post_request_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostRequestTags,
):
    captured_request_id: Union[int, float] = raw_data.captured_request_id
    tag: str = raw_data.tag
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tag": tag,
        "created_at_dt": created_at_dt,
        "captured_request_id": captured_request_id,
    }
    new_request_tags = models.RequestTags(**record_to_be_added)
    db.add(new_request_tags)
    db.commit()
    db.refresh(new_request_tags)
    request_tags_inserted_record = new_request_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"request_tags_inserted_record": request_tags_inserted_record},
    }
    return res


async def put_request_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRequestTagsId,
):
    id: str = raw_data.id
    captured_request_id: Union[int, float] = raw_data.captured_request_id
    tag: str = raw_data.tag
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RequestTags)
    query = query.filter(and_(models.RequestTags.id == id))
    request_tags_edited_record = query.first()

    if request_tags_edited_record:
        for key, value in {
            "id": id,
            "tag": tag,
            "created_at_dt": created_at_dt,
            "captured_request_id": captured_request_id,
        }.items():
            setattr(request_tags_edited_record, key, value)

        db.commit()

        db.refresh(request_tags_edited_record)

        request_tags_edited_record = (
            request_tags_edited_record.to_dict()
            if hasattr(request_tags_edited_record, "to_dict")
            else vars(request_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"request_tags_edited_record": request_tags_edited_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def delete_request_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RequestTags)
    query = query.filter(and_(models.RequestTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        request_tags_deleted = record_to_delete.to_dict()
    else:
        request_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"request_tags_deleted": request_tags_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """UjAaUm-5DbS8O5ezQZrR-_7P7Lkc4kKFz7twUEBkPgg="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """UjAaUm-5DbS8O5ezQZrR-_7P7Lkc4kKFz7twUEBkPgg="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """UjAaUm-5DbS8O5ezQZrR-_7P7Lkc4kKFz7twUEBkPgg=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
