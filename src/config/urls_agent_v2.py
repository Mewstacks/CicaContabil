from django.urls import path

from apps.crosscheck import agent_api as crosscheck_agent
from apps.intelligence import agent_v2, dominio_sources, native_ledger, native_titles
from apps.intelligence.portfolio import company_scan
from apps.profitability import agent_api as profitability_agent
from apps.rpa import agent_api as rpa_agent
from apps.triage import agent_folders, agent_inbox

urlpatterns = [
    path("rpa/next", rpa_agent.next_job, name="agent-v2-rpa-next"),
    path("rpa/<uuid:job_id>/heartbeat", rpa_agent.heartbeat, name="agent-v2-rpa-heartbeat"),
    path("rpa/<uuid:job_id>/artifacts", rpa_agent.artifact, name="agent-v2-rpa-artifact"),
    path("rpa/<uuid:job_id>/complete", rpa_agent.complete, name="agent-v2-rpa-complete"),
    path("rpa/<uuid:job_id>/failure", rpa_agent.failure, name="agent-v2-rpa-failure"),
    path("titles/next", native_titles.next_job, name="agent-v2-titles-next"),
    path(
        "titles/<uuid:job_id>/complete", native_titles.complete_job, name="agent-v2-titles-complete"
    ),
    path("titles/<uuid:job_id>/failure", native_titles.fail_job, name="agent-v2-titles-failure"),
    path("sources/next", dominio_sources.next_job, name="agent-v2-sources-next"),
    path(
        "sources/<uuid:job_id>/complete",
        dominio_sources.complete_job,
        name="agent-v2-sources-complete",
    ),
    path(
        "sources/<uuid:job_id>/failure", dominio_sources.fail_job, name="agent-v2-sources-failure"
    ),
    path("ledger/next", native_ledger.next_job, name="agent-v2-ledger-next"),
    path(
        "ledger/<uuid:job_id>/complete", native_ledger.complete_job, name="agent-v2-ledger-complete"
    ),
    path("ledger/<uuid:job_id>/failure", native_ledger.fail_job, name="agent-v2-ledger-failure"),
    path("dominio/portfolio/companies", company_scan, name="agent-v2-dominio-portfolio-companies"),
    path("enroll", agent_v2.enroll, name="agent-v2-enroll"),
    path("heartbeat", agent_v2.heartbeat, name="agent-v2-heartbeat"),
    path(
        "configuration/next",
        agent_v2.next_configuration,
        name="agent-v2-configuration-next",
    ),
    path("backups/next", agent_v2.next_backup, name="agent-v2-backup-next"),
    path("inbox/upload", agent_inbox.upload_inbox_file, name="agent-v2-inbox-upload"),
    path("files/next", agent_v2.next_file_job, name="agent-v2-file-next"),
    path("folders/next", agent_folders.next_folder_job, name="agent-v2-folder-next"),
    path(
        "folders/<uuid:job_id>/complete",
        agent_folders.complete_folder_job,
        name="agent-v2-folder-complete",
    ),
    path(
        "files/<uuid:job_id>/download",
        agent_v2.download_file_job,
        name="agent-v2-file-download",
    ),
    path(
        "files/<uuid:job_id>/complete",
        agent_v2.complete_file_job,
        name="agent-v2-file-complete",
    ),
    path(
        "backups/<uuid:batch_id>/download",
        agent_v2.download_backup,
        name="agent-v2-backup-download",
    ),
    path(
        "dominio/companies",
        agent_v2.sync_local_companies,
        name="agent-v2-dominio-companies",
    ),
    path(
        "dominio/bank-entries",
        agent_v2.sync_local_bank_entries,
        name="agent-v2-dominio-bank-entries",
    ),
    path("sync/<str:capability>", agent_v2.sync_capability, name="agent-v2-sync"),
    path("certificate/renew", agent_v2.renew_certificate, name="agent-v2-renew"),
    path(
        "profitability/datasets",
        profitability_agent.datasets,
        name="agent-v2-profitability-datasets",
    ),
    path(
        "profitability/runs",
        profitability_agent.open_run,
        name="agent-v2-profitability-run-open",
    ),
    path(
        "profitability/runs/<uuid:run_id>/batches",
        profitability_agent.append_batch,
        name="agent-v2-profitability-run-batch",
    ),
    path(
        "profitability/runs/<uuid:run_id>/complete",
        profitability_agent.complete_run,
        name="agent-v2-profitability-run-complete",
    ),
    path(
        "profitability/runs/<uuid:run_id>/failure",
        profitability_agent.fail_run,
        name="agent-v2-profitability-run-failure",
    ),
    path("contraprova/jobs/next", crosscheck_agent.next_job, name="agent-v2-crosscheck-next"),
    path(
        "contraprova/jobs/<uuid:job_id>/batches",
        crosscheck_agent.append_batch,
        name="agent-v2-crosscheck-batch",
    ),
    path(
        "contraprova/jobs/<uuid:job_id>/complete",
        crosscheck_agent.complete_job,
        name="agent-v2-crosscheck-complete",
    ),
    path(
        "contraprova/jobs/<uuid:job_id>/failure",
        crosscheck_agent.fail_job,
        name="agent-v2-crosscheck-failure",
    ),
]
