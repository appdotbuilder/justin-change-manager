from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from typing import Optional, List, Dict, Any


# Persistent models (stored in database)
class Configuration(SQLModel, table=True):
    __tablename__ = "configurations"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    app_code: str = Field(max_length=255)
    app_token: str = Field(max_length=1000)
    user: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = Field(default=True)


class ItilChangeRequest(SQLModel, table=True):
    __tablename__ = "itil_change_requests"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    flowlsh: Optional[str] = Field(default=None, max_length=255, unique=True)  # ITIL ID
    domain_name: str = Field(max_length=255)
    change_reason: str = Field(max_length=1000)
    title: str = Field(max_length=500)
    plan_start_datetime: datetime

    # Fixed values from demo script
    batches: int = Field(default=2)
    change_type: int = Field(default=2)
    creator: str = Field(max_length=255)
    executor: str = Field(max_length=255)
    trigger_mode: int = Field(default=0)

    # JSON field for detail structure
    detail: Dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))

    # Tracking fields
    status: str = Field(default="created", max_length=50)  # created, started, ended
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Configuration reference
    configuration_id: Optional[int] = Field(default=None, foreign_key="configurations.id")
    configuration: Optional[Configuration] = Relationship()

    # Relationships
    executions: List["ChangeExecution"] = Relationship(back_populates="change_request")
    api_responses: List["ApiResponse"] = Relationship(back_populates="change_request")


class ChangeExecution(SQLModel, table=True):
    __tablename__ = "change_executions"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    change_request_id: int = Field(foreign_key="itil_change_requests.id")
    execution_type: str = Field(max_length=50)  # start, end
    ip: Optional[str] = Field(default=None, max_length=45)  # For end execution
    domain_name: Optional[str] = Field(default=None, max_length=255)  # For end execution
    executed_at: datetime = Field(default_factory=datetime.utcnow)
    success: bool = Field(default=False)

    # Relationship
    change_request: ItilChangeRequest = Relationship(back_populates="executions")


class ApiResponse(SQLModel, table=True):
    __tablename__ = "api_responses"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    change_request_id: Optional[int] = Field(default=None, foreign_key="itil_change_requests.id")
    endpoint: str = Field(max_length=255)  # createAuto, startChangeExec, endChangeExec, getChangeMessage
    http_status_code: int
    response_data: Dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))
    request_data: Dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    success: bool = Field(default=False)
    error_message: Optional[str] = Field(default=None, max_length=1000)

    # Relationship
    change_request: Optional[ItilChangeRequest] = Relationship(back_populates="api_responses")


# Non-persistent schemas (for validation, forms, API requests/responses)
class ConfigurationCreate(SQLModel, table=False):
    app_code: str = Field(max_length=255)
    app_token: str = Field(max_length=1000)
    user: str = Field(max_length=255)


class ConfigurationUpdate(SQLModel, table=False):
    app_code: Optional[str] = Field(default=None, max_length=255)
    app_token: Optional[str] = Field(default=None, max_length=1000)
    user: Optional[str] = Field(default=None, max_length=255)


class ItilChangeRequestCreate(SQLModel, table=False):
    domain_name: str = Field(max_length=255)
    change_reason: str = Field(max_length=1000)
    title: str = Field(max_length=500)
    plan_start_datetime: datetime
    creator: str = Field(max_length=255)
    executor: str = Field(max_length=255)
    configuration_id: Optional[int] = Field(default=None)


class ItilChangeRequestUpdate(SQLModel, table=False):
    flowlsh: Optional[str] = Field(default=None, max_length=255)
    status: Optional[str] = Field(default=None, max_length=50)
    updated_at: Optional[datetime] = Field(default=None)


class ChangeExecutionCreate(SQLModel, table=False):
    change_request_id: int
    execution_type: str = Field(max_length=50)
    ip: Optional[str] = Field(default=None, max_length=45)
    domain_name: Optional[str] = Field(default=None, max_length=255)


class ApiResponseCreate(SQLModel, table=False):
    change_request_id: Optional[int] = Field(default=None)
    endpoint: str = Field(max_length=255)
    http_status_code: int
    response_data: Dict[str, Any] = Field(default_factory=dict)
    request_data: Dict[str, Any] = Field(default_factory=dict)
    success: bool = Field(default=False)
    error_message: Optional[str] = Field(default=None, max_length=1000)


# API Request/Response schemas for Justin.com ITIL API
class JustinApiHeaders(SQLModel, table=False):
    app_code: str
    app_token: str
    user: str


class ChangeCmdbItem(SQLModel, table=False):
    domain_name: str = Field(alias="domainName")
    ip: Optional[str] = Field(default=None)


class CreateAutoRequest(SQLModel, table=False):
    batches: int = Field(default=2)
    change_type: int = Field(default=2, alias="changeType")
    change_reason: str = Field(alias="changeReason")
    creator: str
    executor: str
    plan_start_date_time: str = Field(alias="planStartDateTime")  # "YYYY-MM-DD HH:MM:SS"
    title: str
    trigger_mode: int = Field(default=0, alias="triggerMode")
    change_cmdb_list: List[ChangeCmdbItem] = Field(alias="changeCmdbList")
    detail: Dict[str, Any] = Field(
        default_factory=lambda: {
            "changeContent": "string",
            "changeMethod": "string",
            "changePurpose": "string",
            "changeScope": "string",
            "emergencyPlan": "string",
            "riskAnalysis": "string",
            "testMethod": "string",
        }
    )


class CreateAutoResponse(SQLModel, table=False):
    success: bool
    flowlsh: Optional[str] = Field(default=None)  # ITIL ID
    message: Optional[str] = Field(default=None)
    error_code: Optional[str] = Field(default=None)


class StartChangeExecRequest(SQLModel, table=False):
    flowlsh: str  # ITIL ID


class StartChangeExecResponse(SQLModel, table=False):
    success: bool
    message: Optional[str] = Field(default=None)
    error_code: Optional[str] = Field(default=None)


class EndChangeExecRequest(SQLModel, table=False):
    flowlsh: str  # ITIL ID
    change_cmdb_list: List[ChangeCmdbItem] = Field(alias="changeCmdbList")


class EndChangeExecResponse(SQLModel, table=False):
    success: bool
    message: Optional[str] = Field(default=None)
    error_code: Optional[str] = Field(default=None)


class GetChangeMessageRequest(SQLModel, table=False):
    flowlsh: str  # ITIL ID


class GetChangeMessageResponse(SQLModel, table=False):
    success: bool
    data: Optional[Dict[str, Any]] = Field(default=None)
    message: Optional[str] = Field(default=None)
    error_code: Optional[str] = Field(default=None)


# Form schemas for UI
class ConfigurationFormData(SQLModel, table=False):
    app_code: str = Field(default="", max_length=255)
    app_token: str = Field(default="", max_length=1000)
    user: str = Field(default="", max_length=255)


class CreateChangeFormData(SQLModel, table=False):
    domain_name: str = Field(default="", max_length=255)
    change_reason: str = Field(default="", max_length=1000)
    title: str = Field(default="", max_length=500)
    plan_start_datetime: str = Field(default="")  # String input for datetime picker


class ManageChangeFormData(SQLModel, table=False):
    itil_id: str = Field(default="", max_length=255)
    ip: str = Field(default="", max_length=45)  # For end execution
    domain_name: str = Field(default="", max_length=255)  # For end execution


class ApiResponseDisplay(SQLModel, table=False):
    endpoint: str
    http_status_code: int
    success: bool
    response_data: Dict[str, Any]
    timestamp: str  # ISO formatted datetime
    error_message: Optional[str] = Field(default=None)
