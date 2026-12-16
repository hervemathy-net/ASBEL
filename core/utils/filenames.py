"""
Filenames — Names of the files stored inside an ASB€L session container
Copyright (C) 2026 Hervé Mathy - GNU GPLv3

Centralising these names keeps the on-disk layout of a ``.asbel`` container documented
in a single place and avoids typos scattered across the code base.

This module must stay free of imports so that every layer can use it without risking
circular imports.
"""

META_FILE = "meta.json"  # Fiscal year metadata (organization identity, year, opening balances, flags)
JOURNAL_FILE = "journal.json"  # List of journal entries
MEMBERS_FILE = "members.json"  # Member register
DEADLINES_FILE = "deadlines.json"  # Legal and fiscal deadlines
CAMPAIGNS_FILE = "campaigns.json"  # Sales campaigns
CAMPAIGN_EXPORT_FILE = "campaign_export.json"  # Export of a campaign for another device
COUNTER_TICKETS_FILE = "counter_tickets.json"  # Tickets sold at the counter
COUNTER_SESSION_FILE = "counter_session.json"  # Configuration and state of the current counter session
COUNTER_EXPORT_FILE = "counter_export.json"  # Export of the counter for another device
GOVERNANCE_FILE = "governance.json"  # General assembly / board minutes register
CONVOCATIONS_FILE = "convocations.json"  # Notices convening the members to an assembly or a board meeting
VOTING_RULES_FILE = "voting_rules.json"  # Majority and quorum required for each kind of agenda point
IMPORT_PRESETS_FILE = "import_presets.json"  # Bank statement import presets (CSV column mappings)
REASONS_CATEGORIES_FILE = "reasons.json"  # Reasons and their sub-categories
BUDGET_FILE = "budget.json"  # Forecast budget: amount planned for each income and expense account
FIXED_ASSETS_FILE = "fixed_assets.json"  # Register of the fixed assets depreciated over several years
DOCUMENTS_META_FILE = "documents_meta.json"  # Categories and notes of the supporting documents
DOCUMENTS_DIR = "documents"  # Directory holding the supporting documents
SESSION_LOG_FILE = "asbel_session.log"  # Log file of the active session
