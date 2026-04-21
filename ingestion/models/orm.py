from sqlalchemy import DateTime, Float, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from ingestion.database import Base


class DisasterEventORM(Base):
    __tablename__ = "disaster_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    source_type: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lon: Mapped[float] = mapped_column(Float, nullable=False)
    location_name: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    country: Mapped[str] = mapped_column(String(100), nullable=False, default="", index=True)
    severity: Mapped[float] = mapped_column(Float, nullable=False, index=True)
    effective_severity: Mapped[float] = mapped_column(Float, nullable=False, default=0, index=True)
    timestamp: Mapped[str] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    action: Mapped[str] = mapped_column(Text, nullable=False, default="")
    dedup_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    ingested_at: Mapped[str] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        Index("ix_type_ts", "source_type", "timestamp"),
        Index("ix_type_sev", "source_type", "severity"),
        Index("ix_type_effsev", "source_type", "effective_severity"),
    )
