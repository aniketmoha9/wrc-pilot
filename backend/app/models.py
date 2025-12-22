import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import EmailStr, BaseModel, Field as PydField
from sqlmodel import SQLModel, Field, Column, JSON, Relationship


# wxO Agent Builder
class ChatRequest(BaseModel):
    query: str
    agent_id: Optional[str] = None
    thread_id: Optional[str] = None


# General
class Message(SQLModel):
    message: str


# JSON payload containing access token
class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"


# Contents of JWT token
class TokenPayload(SQLModel):
    sub: str | None = None


# New password payload
class NewPassword(SQLModel):
    token: str
    new_password: str = Field(min_length=8, max_length=40)


# User Model
class User(SQLModel):
    id: uuid.UUID
    email: EmailStr = Field(unique=True, max_length=255)
    hashed_password: str
    is_active: bool = Field(default=True)
    is_superuser: bool = Field(default=False)
    full_name: Optional[str] = Field(default=None, max_length=255)


class UserBase(SQLModel):
    email: EmailStr = Field(unique=True, max_length=255)
    is_active: bool = Field(default=True)
    is_superuser: bool = Field(default=False)
    full_name: Optional[str] = Field(default=None, max_length=255)


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=40)


class UserRegister(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=40)
    full_name: str | None = Field(default=None, max_length=255)
    access_password: str | None = Field(default=None, max_length=255)


class UserUpdate(UserBase):
    email: EmailStr | None = Field(default=None, max_length=255)
    password: str | None = Field(default=None, min_length=8, max_length=40)


class UserUpdateMe(SQLModel):
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = Field(default=None, max_length=255)


class UpdatePassword(SQLModel):
    current_password: str = Field(min_length=8, max_length=40)
    new_password: str = Field(min_length=8, max_length=40)


class UserPublic(UserBase):
    id: uuid.UUID


class UsersPublic(SQLModel):
    data: list[UserPublic]
    count: int


# News
class NewsItem(BaseModel):
    id: uuid.UUID
    title: str
    content: str
    image_url: str
    tags: Optional[List[str]] = PydField(default_factory=list)
    # meta_data: Optional[Dict[str, str]] = PydField(default_factory=dict)
    published_date: datetime
    # created_at: datetime
    # updated_at: datetime


class NewsListResponse(BaseModel):
    news: List[NewsItem]


class NewsSummary(BaseModel):
    id: uuid.UUID
    genai_summary: str
    tags: Optional[List[str]] = PydField(default_factory=list)
    # meta_data: Optional[Dict[str, str]] = PydField(default_factory=dict)
    published_date: datetime
    # created_at: datetime
    # updated_at: datetime


# Season
class SeasonItem(BaseModel):
    id: uuid.UUID
    year: int


class SeasonListResponse(BaseModel):
    seasons: List[SeasonItem]


# Rally
class RallyItem(BaseModel):
    id: uuid.UUID
    name: str
    status: str
    genai_summary: str
    meta_data: Optional[Dict[str, str]] = PydField(default_factory=dict)
    created_at: datetime
    updated_at: datetime


class RallyListResponse(BaseModel):
    rallies: List[RallyItem]


# Stages
class StageBase(BaseModel):
    id: uuid.UUID
    name: str


class StageItem(BaseModel):
    id: uuid.UUID
    name: str
    meta_data: Optional[Dict[str, str]] = PydField(default_factory=dict)
    track_data: Optional[Dict[str, Dict[str, str]]
                         ] = PydField(default_factory=dict)
    roi_segmentation: Optional[Dict[str, str]] = PydField(default_factory=dict)
    created_at: datetime
    updated_at: datetime


class StageListResponse(BaseModel):
    stages: List[StageItem]


class StageWithRallyItem(StageItem):
    rally_id: uuid.UUID


class StageListResponseWithRally(BaseModel):
    stages: List[StageWithRallyItem]


class StageCarItem(BaseModel):
    id: uuid.UUID
    name: str
    meta_data: Optional[Dict[str, str]] = PydField(default_factory=dict)
    created_at: datetime
    updated_at: datetime


class StageWithCarsItem(BaseModel):
    stage_id: uuid.UUID
    stage_name: str
    cars: List[StageCarItem]


class StageWithCarsListResponse(BaseModel):
    stages: List[StageWithCarsItem]


# Driver
class DriverItem(BaseModel):
    id: uuid.UUID
    full_name: str
    image_url: Optional[str]
    overall_driving_styles: Optional[Dict[str, str]] = PydField(
        default_factory=dict)
    meta_data: Optional[Dict[str, str]] = PydField(default_factory=dict)
    created_at: datetime
    updated_at: datetime


class DriverListResponse(BaseModel):
    drivers: List[DriverItem]


# Car
class CarItem(BaseModel):
    id: uuid.UUID
    name: str
    meta_data: Optional[Dict[str, str]] = PydField(default_factory=dict)
    created_at: datetime
    updated_at: datetime


class CarListResponse(BaseModel):
    cars: List[CarItem]


# Telemetry
class TelemetryItem(BaseModel):
    id: uuid.UUID
    meta_data: Optional[Dict[str, str]] = PydField(default_factory=dict)
    created_at: datetime
    updated_at: datetime


class TelemetryItems(BaseModel):
    telemetry: List[TelemetryItem]


class TelemetryDataPoint(BaseModel):
    telemetry_id: str
    time: float
    lat: Optional[float]
    lon: Optional[float]
    altitude: Optional[float]
    elapsed_time_s: float
    p_f_brake_bar: float
    p_r_brake_bar: float
    pps_100_pct: float
    rpm: float
    sy_ac_s_vehicle_kph: float
    sy_x_dist_stage_km: float
    x_brake_mc_hand_mm: float
    x_gear_pos: float
    x_steer_angle_deg: float
    p_f_brake_bar_norm: float
    pss_norm: float
    handbrake_norm: float
    gear: float
    speed: float
    throttle: float
    brake: float
    acc_lon: float
    acc_lat: float
    acc_z: float  
    # accx_g: float
    # accy_g: float
    # accz_g: float
    # m_gyro_off_dps: float
    


# class TelemetryDataPointWithDriver(BaseModel):
#     telemetry_id: str
#     driver_id: str  # Added to identify which driver
#     time: float
#     accx_g: float
#     accy_g: float
#     accz_g: float
#     elapsed_time_s: float
#     m_gyro_off_dps: float
#     p_f_brake_bar: float
#     p_r_brake_bar: float
#     pps_100_pct: float
#     rpm: float
#     sy_ac_s_vehicle_kph: float
#     sy_x_dist_stage_km: float
#     x_brake_mc_hand_mm: float
#     x_gear_pos: float
#     x_steer_angle_deg: float
#     p_f_brake_bar_norm: float
#     pss_norm: float
#     handbrake_norm: float

class StageDriverTelemetry(BaseModel):
    telemetry_id: str
    driver_id: str
    data_points: List[TelemetryDataPoint]
    original_count: int
    returned_count: int

class StageTelemetryResponse(BaseModel):
    stage_id: str
    drivers: List[StageDriverTelemetry]
    total_drivers: int


# Polls and Votes
class PollOptionItem(BaseModel):
    id: uuid.UUID
    text: str


class PollItem(BaseModel):
    id: uuid.UUID
    question: str
    created_at: datetime
    updated_at: datetime
    expires_at: datetime


class PollDetailResponse(BaseModel):
    poll: PollItem
    options: List[PollOptionItem]


class PollListResponse(BaseModel):
    polls: List[PollItem]


class PollVoteResponse(BaseModel):
    message: str
    option_id: str
    vote_id: str


class PollResultItem(BaseModel):
    option_id: uuid.UUID
    option_text: str
    votes: int


class PollResultsResponse(BaseModel):
    poll: str
    expires_at: datetime
    results: List[PollResultItem]


class PollVoterItem(BaseModel):
    vote_id: uuid.UUID
    user_id: uuid.UUID
    user_name: Optional[str]
    user_email: Optional[str]
    option_id: uuid.UUID
    option_text: str
    voted_at: datetime


class PollVoterListResponse(BaseModel):
    poll: str
    total_voters: int
    voters: List[PollVoterItem]


class OptionVoterItem(BaseModel):
    vote_id: uuid.UUID
    user_id: uuid.UUID
    user_name: Optional[str]
    user_email: Optional[str]
    voted_at: datetime


class OptionVoterListResponse(BaseModel):
    option: str
    total_voters: int
    users: List[OptionVoterItem]


# Driver Analysis
class DriverSeasonResponse(BaseModel):
    driver_id: uuid.UUID
    driver_name: str
    driver_image: Optional[str] = None
    overall_driving_styles: Dict[str, Any] = {}
    meta_data: Dict[str, Any] = {}


class DriverRallyResponse(BaseModel):
    driver_id: uuid.UUID
    rally_id: uuid.UUID
    driver_name: str
    driver_image: Optional[str] = None
    overall_driving_styles: Dict[str, Any] = {}
    meta_data: Dict[str, Any] = {}
    rally_specific_driving_styles: Dict[str, Any] = {}


class DriverStageResponse(BaseModel):
    driver_id: uuid.UUID
    stage_id: uuid.UUID
    driver_name: str
    driver_image: Optional[str] = None
    overall_driving_styles: Dict[str, Any] = {}
    meta_data: Dict[str, Any] = {}
    stage_specific_driving_styles: Dict[str, Any] = {}
    roi_specific_driving_styles: Dict[str, Any] = {}
