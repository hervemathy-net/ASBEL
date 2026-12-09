"""
Package core.managers — Gestionnaires Métier ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.config import ConfigManager
from core.managers.container import AsbelContainerManager, ArchiveManager
from core.managers.session import SessionManager
from core.managers.regulatory import RegulatoryManager
from core.managers.pcmn import PCMNManager
from core.managers.pdf_report import PdfReportManager
from core.managers.bank_parser import BankParserManager
from core.managers.legal_calendar import LegalCalendarManager
from core.managers.governance import GovernanceManager
from core.managers.exercise import ExerciseManager
from core.managers.campaign import CampaignManager
from core.managers.counter import CounterManager
from core.managers.member import MemberManager
from core.managers.i18n import I18nManager

__all__ = [
    "ConfigManager",
    "AsbelContainerManager",
    "ArchiveManager",
    "SessionManager",
    "RegulatoryManager",
    "PCMNManager",
    "PdfReportManager",
    "BankParserManager",
    "LegalCalendarManager",
    "GovernanceManager",
    "ExerciseManager",
    "CampaignManager",
    "CounterManager",
    "MemberManager",
    "I18nManager"
]
